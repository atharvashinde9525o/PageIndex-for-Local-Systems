import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import pymupdf


def test_pdf_index_and_retrieval(tmp_path, monkeypatch):
    requests = []

    class GroqMock(BaseHTTPRequestHandler):
        def do_POST(self):
            assert self.path == "/openai/v1/chat/completions"
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(body)
            system = body["messages"][0]["content"]
            message = None
            finish = "stop"
            if "Verify candidate PDF section headings" in system:
                candidates = json.loads(body["messages"][-1]["content"])
                content = json.dumps({"accepted": [item["structure"] for item in candidates]})
                assert body["response_format"] == {"type": "json_object"}
            elif body.get("tools") and body["messages"][-1]["role"] == "user":
                message = {
                    "role": "assistant", "content": None,
                    "tool_calls": [{"id": "call_1", "type": "function", "function": {
                        "name": "search_document", "arguments": json.dumps({"query": "annual leave"})
                    }}],
                }
                content = None
                finish = "tool_calls"
            elif body.get("tools"):
                content = "Annual leave is 20 days. [p. 2]"
            else:
                content = "Synthetic section summary."
            response = json.dumps({
                "id": "mock",
                "object": "chat.completion",
                "created": 0,
                "model": body["model"],
                "choices": [{
                    "index": 0,
                    "message": message or {"role": "assistant", "content": content},
                    "finish_reason": finish,
                }],
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(response)))
            self.end_headers()
            self.wfile.write(response)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), GroqMock)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    monkeypatch.setenv("LLM_API_KEY", "mock-key")
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{server.server_port}/openai/v1")
    monkeypatch.setenv("MODEL_ID", "mock-model")
    try:
        from core import index_store
        from core.chatbot import answer_question
        from core.index_builder import build_index
        from core.pdf_parser import extract_pages
        from core.retriever import retrieve

        pdf = tmp_path / "sample.pdf"
        with pymupdf.open() as doc:
            page = doc.new_page()
            page.insert_text((72, 72), "1. Introduction")
            page.insert_text((72, 100), "This policy covers annual leave.")
            page = doc.new_page()
            page.insert_text((72, 72), "2. Leave")
            page.insert_text((72, 100), "Annual leave is 20 days.")
            doc.save(pdf)
        pages = extract_pages(str(pdf))
        tree = build_index(pages, add_summaries=True, add_description=True)
        assert requests
        assert all(r["model"] == "mock-model" for r in requests)
        monkeypatch.setattr(index_store, "RESULTS_DIR", tmp_path / "results")
        index_store.save_index(tree, pdf.name)
        assert index_store.load_index(pdf.name) == tree
        answer = retrieve("How much annual leave?", tree, pages)
        assert "20 days" in answer["answer"]
        assert "[p. 2]" in answer["answer"]
        generated = answer_question("How much annual leave?", tree, pages)
        assert generated["citations"] == [2]
        assert "20 days" in generated["answer"]
        assert any("Verify candidate PDF section headings" in r["messages"][0]["content"] for r in requests)
        assert any(r.get("tools") for r in requests)
        assert any(r["messages"][-1]["role"] == "tool" for r in requests)
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
