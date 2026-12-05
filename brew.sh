sudo apt update
sudo apt install docker.io -y
sudo systemctl start docker
sudo systemctl enable docker

ssh -i path/to/your-key.pem ubuntu@your-ec2-ip
docker build -t agbakoai-backend .
docker run -d -p 5000:5000 --name agbakoai-backend agbakoai-backend
curl http://localhost:5000

cd /path/to/frontend
vercel login
vercel deploy

sudo apt install certbot -y
sudo apt install python3-certbot-nginx -y

sudo certbot --nginx -d webapp4.com -d www.webapp4.com

https://webapp4.com

python3 scripts/build_site_index.py --out _site/index.md
python3 scripts/build_site_index.py --check --out _site/index.md
python3 - <<'EOF'
from pathlib import Path
from scripts.build_site_index import render_site_index

sample = Path("README.md").read_text(encoding="utf-8")
out_a = render_site_index(sample)
out_b = render_site_index(sample)
assert out_a == out_b
assert "/v1/tasks/{industry}/{task}" in out_a
assert "503" in out_a
print("ASSERTIONS_PASSED")
EOF
