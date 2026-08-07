#!/bin/bash
echo "================================"
echo "  Install Dependencies Knalpot  "
echo "================================"

pip install fastapi uvicorn python-multipart --break-system-packages

echo ""
echo "================================"
echo "  Jalankan server dengan:"
echo "  python3 server.py"
echo "================================"
