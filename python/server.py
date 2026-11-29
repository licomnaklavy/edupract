import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import greenhouse_hub as hub

# Инициализируем хранилище при старте сервера
hub.init_storage()

class HubAPI(BaseHTTPRequestHandler):
    def _send_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        try:
            if path == '/batches':
                # Возвращаем список всех партий
                self._send_response(list(hub.batches.values()))
            else:
                self._send_response({"error": "Unknown endpoint"}, 404)
        except Exception as e:
            self._send_response({"error": str(e)}, 500)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        
        # Читаем тело запроса (JSON)
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_response({"error": "Empty body"}, 400)
            return
            
        post_data = self.rfile.read(content_length).decode('utf-8')
        try:
            data = json.loads(post_data)
        except json.JSONDecodeError:
            self._send_response({"error": "Invalid JSON"}, 400)
            return

        try:
            if path == '/register':
                res = hub.register_user(data['login'], data['name'], data['role'])
                self._send_response({"success": res})
                
            elif path == '/create_batch':
                bid = hub.create_batch(data['supplier'], data['culture_id'], data['volume'], data['date'])
                self._send_response({"batch_id": bid})
                
            elif path == '/attach_doc':
                did = hub.attach_document(data['batch_id'], data['uploader'], data['type'], data['number'])
                self._send_response({"doc_id": did})
                
            elif path == '/validate':
                res = hub.validate_batch_package(data['batch_id'])
                self._send_response(res)
                
            elif path == '/route':
                res = hub.route_to_buyer(data['batch_id'], data['buyer'])
                self._send_response({"success": res})
                
            else:
                self._send_response({"error": "Unknown endpoint"}, 404)
                
        except Exception as e:
            self._send_response({"error": str(e)}, 500)

def run(server_class=HTTPServer, handler_class=HubAPI, port=8080):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f"==================================================")
    print(f" СЕРВЕР ХАБА ЗАПУЩЕН НА ПОРТУ {port}")
    print(f" Ожидание подключений клиентов...")
    print(f"==================================================")
    httpd.serve_forever()

if __name__ == '__main__':
    run()