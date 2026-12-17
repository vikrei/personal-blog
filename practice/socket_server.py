
import socket

host = "127.0.0.1"
port = 8081

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((host, port))
    server.listen()

    print(f"Server is running at http://{host}:{port}")

    while True:
        connection, address = server.accept()

        with connection:
            request = connection.recv(4096)

            if not request:
                continue

            print("Received request:")
            print(request.decode("utf-8", errors="replace").split("\r\n")[0])

            body = b"<h1>Hello from my Python server!</h1>"

            response = (
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Type: text/html; charset=utf-8\r\n"
                b"Content-Length: " + str(len(body)).encode() + b"\r\n"
                b"Connection: close\r\n"
                b"\r\n" + body
            )

            connection.sendall(response)
