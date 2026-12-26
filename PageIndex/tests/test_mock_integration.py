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
            response = json.dumps({
                "id": "mock",
                "object": "chat.completion",
                "created": 0,
                "model": body["model"],
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": "Synthetic section summary."},
                    "finish_reason": "stop",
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
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
