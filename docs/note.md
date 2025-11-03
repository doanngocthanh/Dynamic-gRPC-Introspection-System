# README — Common Commands

Ghi nhanh các lệnh hay dùng cho dự án.

## Chuyển thư mục và chạy Maven Java client (Windows)
```powershell
cd C:\WorkSpace2\my-grpc-client
.\mvnw.cmd exec:java -q
```

## Kích hoạt virtualenv PowerShell và sinh code gRPC (Python)
```powershell
C:\WorkSpace2\grpc2\.venv\Scripts\Activate.ps1
python -m grpc_tools.protoc -I../protos --python_out=./generated --grpc_python_out=./generated ../protos/generic_data.proto ../protos/introspection.proto
```

Ghi chú:
- Chạy lệnh Activate.ps1 trong PowerShell (có thể cần chỉnh ExecutionPolicy nếu bị chặn).
- Thư mục `generated` sẽ chứa các file Python sinh ra từ `.proto`.
- Điều chỉnh đường dẫn `-I` và các file `.proto` theo cấu trúc dự án.