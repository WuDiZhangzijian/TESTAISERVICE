from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from typing import List, Dict, Callable
import time
import asyncio

from app.models import (
    FeatureType,
    RunRequest,
    RunResponse,
    TaskSubmitRequest,
    TaskSubmitResponse,
    TaskStatusResponse,
)
from app.llm_client import llm_client
from app.store import store

app = FastAPI(title="Mini AI Backend", version="0.1.0")

FEATURES: List[FeatureType] = [
    "translate_zh_en",
    "translate_en_zh",
    "summarize",
]

SYNC_FUNCS: Dict[str, Callable[[str], str]] = {
    "translate_zh_en": llm_client.translate_zh_en,
    "translate_en_zh": llm_client.translate_en_zh,
    "summarize": llm_client.summarize,
}

STREAM_FUNCS: Dict[str, Callable[[str], "async_stream_generator"]] = {
    "translate_zh_en": llm_client.stream_translate_zh_en,
    "translate_en_zh": llm_client.stream_translate_en_zh,
    "summarize": llm_client.stream_summarize,
}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/features")
def get_features() -> List[str]:
    return FEATURES


@app.post("/run", response_model=RunResponse)
def run_feature(req: RunRequest):
    if req.feature not in FEATURES:
        raise HTTPException(status_code=400, detail="unsupported feature")

    if not req.stream:
        result = SYNC_FUNCS[req.feature](req.input_text)
        return RunResponse(feature=req.feature, input_text=req.input_text, result=result)

    def sse_generator():
        yield "event: start\n" "data: streaming\n\n"
        for chunk in STREAM_FUNCS[req.feature](req.input_text):
            yield f"event: chunk\n" f"data: {chunk}\n\n"
        yield "event: end\n" "data: done\n\n"

    return StreamingResponse(sse_generator(), media_type="text/event-stream")


# Async Task APIs
@app.post("/tasks", response_model=TaskSubmitResponse)
def submit_task(req: TaskSubmitRequest, bg: BackgroundTasks):
    if req.feature not in FEATURES:
        raise HTTPException(status_code=400, detail="unsupported feature")
    job_id = store.create_job(req.feature, req.input_text)
    store.set_status(job_id, "running")

    def worker(job_id: str, feature: str, text: str):
        try:
            # 流式写入分片
            for chunk in STREAM_FUNCS[feature](text):
                store.add_chunk(job_id, chunk)
            # 完成后写入最终结果
            result = SYNC_FUNCS[feature](text)
            store.set_result(job_id, result)
            store.set_status(job_id, "completed")
        except Exception as e:  # noqa: BLE001
            store.set_error(job_id, str(e))
            store.set_status(job_id, "failed")

    bg.add_task(worker, job_id, req.feature, req.input_text)
    return TaskSubmitResponse(job_id=job_id, status="running")


@app.get("/tasks/{job_id}", response_model=TaskStatusResponse)
def get_task(job_id: str):
    job = store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return TaskStatusResponse(
        job_id=job_id,
        status=job["status"],
        feature=job["feature"],
        input_text=job["input_text"],
        result=job.get("result"),
        error=job.get("error"),
        chunks=job.get("chunks"),
    )


@app.get("/tasks/{job_id}/stream")
def stream_task(job_id: str):
    job = store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")

    async def sse():
        yield "event: start\n" "data: subscribe\n\n"
        last_idx = 0
        while True:
            job_now = store.get_job(job_id)
            chunks = job_now.get("chunks", [])
            status = job_now.get("status")

            # 发送新增分片
            while last_idx < len(chunks):
                yield f"event: chunk\n" f"data: {chunks[last_idx]}\n\n"
                last_idx += 1
            
            if status in {"completed", "failed"}:
                # 结束前附带最终状态与结果
                final = job_now.get("result")
                error = job_now.get("error")
                if final:
                    yield f"event: final\n" f"data: {final}\n\n"
                if error:
                    yield f"event: error\n" f"data: {error}\n\n"
                yield "event: end\n" "data: done\n\n"
                break

            await asyncio.sleep(0.1)

    return StreamingResponse(sse(), media_type="text/event-stream")