docker build -t agbakoai:local .
docker run --rm -p 8000:8000 -e AGBAKOAI_ENV=production -e AGBAKOAI_API_KEY="$AGBAKOAI_API_KEY" agbakoai:local
./config.sh --url https://github.com/QUBUHUB-incs/AgbakoAI --token BH6MBWC5MQDJJEF7AG474WTIEKNEM
curl -o actions-runner-linux-arm64-2.323.0.tar.gz -L https://github.com/actions/runner/releases/download/v2.323.0/actions-runner-linux-arm64-2.323.0.tar.gz
sudo mkdir -p /var/www/sites/myproject
echo "<h1>My Project</h1>" | sudo tee /var/www/sites/myproject/index.html
echo "9cb778fffd4c6d8bd74bc4110df7cb8c0122eb62fda30b389318b265d3ade538  actions-runner-linux-arm64-2.323.0.tar.gz" | shasum -a 256 -c

tar xzf ./actions-runner-linux-arm64-2.323.0.tar.gz

pip install speechrecognition transformers pyttsx3 torch
pip install fastapi uvicorn torch
pip install fastapi uvicorn torch
uvicorn neo_server_real:app --reload --host 10.0.0.1 --port 3000
uvicorn neo_server_real:app --reload --host 127.0.0.0 --port 8000
# For Python dependencies
pip install -r requirements.txt

# For Node.js dependencies
npm install

git status
git add agbakoAI.py .gitignore requirements.txt  # add more files if needed
git commit -m "Initial commit of AgbakoAI project files"
git push origin main
sudo systemctl status php8.3-fpm
ls -la /run/php/php8.3-fpm.sock
