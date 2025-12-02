from fastapi import FastAPI
from fastapi.responses import StreamingResponse, HTMLResponse
import asyncio
from typing import AsyncGenerator

app = FastAPI(title="FastAPI Streaming Demo")


async def fake_token_stream() -> AsyncGenerator[bytes, None]:
    """一个简单的异步生成器，模拟分片流式输出。"""
    tokens = [
        "你好，",  # 第 1 块
        "这是一个 FastAPI ",  # 第 2 块
        "流式接口 ",  # 第 3 块
        "Demo 示例。"  # 第 4 块
    ]
    for token in tokens:
        # 模拟处理延迟
        await asyncio.sleep(0.8)
        # 注意需要返回 bytes
        yield token.encode("utf-8")


@app.get("/stream", response_class=StreamingResponse)
async def stream_text():
    """后端流式返回文本（纯文本流）。"""
    return StreamingResponse(
        fake_token_stream(),
        media_type="text/plain; charset=utf-8",
    )


HTML_PAGE = """
<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>FastAPI Streaming Demo</title>
  <style>
    body { font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 40px; }
    button { padding: 8px 16px; font-size: 14px; }
    #output { margin-top: 20px; padding: 12px; border: 1px solid #ddd; border-radius: 6px; min-height: 60px; white-space: pre-wrap; }
  </style>
</head>
<body>
  <h1>FastAPI Streaming Demo</h1>
  <button id="btn">开始流式请求</button>
  <div id="output"></div>

  <script>
    const btn = document.getElementById('btn');
    const output = document.getElementById('output');

    btn.onclick = async () => {
      output.textContent = '';
      btn.disabled = true;
      btn.textContent = '请求中...';
      try {
        const resp = await fetch('/stream');
        if (!resp.body) {
          output.textContent = '当前浏览器不支持 ReadableStream';
          return;
        }
        const reader = resp.body.getReader();
        const decoder = new TextDecoder('utf-8');

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          output.textContent += decoder.decode(value, { stream: true });
        }
      } catch (e) {
        console.error(e);
        output.textContent = '请求失败: ' + e;
      } finally {
        btn.disabled = false;
        btn.textContent = '开始流式请求';
      }
    };
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def index_page():
    """简单网页，前端用 JS 演示流式接收。"""
    return HTMLResponse(HTML_PAGE)


# 方便直接用 `python fastapi_streaming_demo.py` 运行
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("fastapi_streaming_demo:app", host="0.0.0.0", port=8000, reload=True)
