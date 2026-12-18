import sys, qrcode
if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
    raise SystemExit("Usage: python make_qr.py https://your-deployed-app-url")
img = qrcode.make(sys.argv[1])
img.save("PROCRASTI-AI-QR.png")
print("Saved PROCRASTI-AI-QR.png")
