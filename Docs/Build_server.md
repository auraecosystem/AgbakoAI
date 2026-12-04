To issue a free Let's Encrypt SSL certificate for your Nginx setup, you need a real domain in `server_name` pointing to this server, open ports 80 and 443, and Certbot installed. Because your earlier HTTPS config already references `/etc/letsencrypt/live/...`, issue the certificate **before** reloading an Nginx config that points to non-existent certificate files (or run Certbot against your active HTTP server block first).

### 1. Check Prerequisites

* **Real domain & DNS:** Replace `xxxxxxx` in `server_name` with your real domain (for example, `example.com [www.example.com](https://www.example.com)`). Confirm its `A` (and `AAAA`, if used) record points to this server's public IP:
```bash
dig +short A example.com

```


* **Firewall & ports:** Allow HTTP (`80`) and HTTPS (`443`) in UFW (and any cloud security group):
```bash
sudo ufw allow 'Nginx Full'
sudo ufw status

```


* **Active HTTP config:** Ensure Nginx is running and serving port 80 cleanly with a valid `server_name`:
```bash
sudo nginx -t && sudo systemctl reload nginx

```



### 2. Install Certbot

Use **one** installation method so package versions and renewal jobs do not conflict:

* **Snap (recommended by Certbot):**
```bash
sudo snap install --classic certbot
sudo ln -sf /snap/bin/certbot /usr/local/bin/certbot

```


* **APT (Ubuntu/Debian repositories):**
```bash
sudo apt update
sudo apt install -y certbot python3-certbot-nginx

```



### 3. Issue and Install the Certificate

If your server currently runs the HTTP-only port 80 block, let Certbot issue the certificate and update Nginx automatically:

```bash
sudo certbot --nginx --agree-tos --redirect --email you@example.com -d example.com -d www.example.com

```

* **If you already placed the port 443 SSL block in Nginx:** Point `ssl_certificate` and `ssl_certificate_key` to `/etc/letsencrypt/live/[example.com/fullchain.pem](https://example.com/fullchain.pem)` and `/etc/letsencrypt/live/[example.com/privkey.pem](https://example.com/privkey.pem)`, or obtain the certificate first with `sudo certbot certonly --nginx -d example.com` and then reload Nginx.
* **Testing without hitting rate limits:** Add `--test-cert` while debugging DNS or firewall issues, then re-run without `--test-cert` for a trusted production certificate.

### 4. Verify HTTPS and Auto-Renewal

Let's Encrypt certificates last 90 days, and Certbot installs a systemd timer or cron job automatically.

1. **Test Nginx and check timer status:**
```bash
sudo nginx -t && sudo systemctl reload nginx
systemctl status certbot.timer --no-pager || true

```


2. **Run a renewal dry run:**
```bash
sudo certbot renew --dry-run

```


3. **Verify in a browser or with `curl`:** Confirm `[http://example.com](http://example.com)` returns a `301` redirect to `[https://example.com](https://example.com)` and `[https://example.com](https://example.com)` serves your PHP app over TLS.
