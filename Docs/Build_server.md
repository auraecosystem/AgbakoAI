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

**502 Bad Gateway** on Nginx with PHP 8.3-FPM means Nginx reached PHP-FPM (or failed to connect to its socket/port) and got an invalid or empty response—most often due to a stopped PHP-FPM service, socket path/permission mismatch, or worker timeout/exhaustion. **Let's Encrypt validation errors** (such as `404` or connection refused on `/.well-known/acme-challenge/...`) happen when Let's Encrypt's servers cannot reach an HTTP response on port 80 for your domain.

### Troubleshooting 502 Bad Gateway (PHP 8.3-FPM)

1. **Check PHP 8.3-FPM Service Status:** 1 min.
Verify that the PHP 8.3-FPM daemon is running and healthy:

```bash
sudo systemctl status php8.3-fpm --no-pager

```

If it is stopped or failed, start it with `sudo systemctl start php8.3-fpm`.
*Verification:* The output shows `Active: active (running)` in green without recent fatal errors.


2. **Verify Socket Path and Permissions:** 2 min.
Check that the socket file exists and matches your `upstream php` block (`/var/run/php/php8.3-fpm.sock` or `/run/php/php8.3-fpm.sock`), and confirm Nginx can read/write to it:

```bash
ls -la /run/php/php8.3-fpm.sock
grep -E "^(user|group|listen\.owner|listen\.group|listen\.mode)" /etc/php/8.3/fpm/pool.d/www.conf

```

Ensure `listen.owner` and `listen.group` match Nginx's worker user (`nginx` or `www-data`), then reload `php8.3-fpm` if changed.
*Verification:* `ls -la` lists the `.sock` file with `srw-rw----` permissions and the matching user/group.


3. **Inspect Nginx and PHP-FPM Logs:** 2 min.
Check both error logs right after triggering a 502 request to pinpoint whether PHP crashed, timed out, or hit worker limits:

```bash
sudo tail -n 30 /var/log/nginx/error.log /var/log/php8.3-fpm.log

```

If you see `server reached pm.max_children setting`, increase `pm.max_children` in `/etc/php/8.3/fpm/pool.d/www.conf` and reload `php8.3-fpm`. If a script runs past 60s, raise `fastcgi_read_timeout` in Nginx and `request_terminate_timeout` in `www.conf`.
*Verification:* Re-requesting a PHP page returns HTTP `200` (or expected app status) instead of `502`, with no new `connect() failed` or `max_children` entries in the logs.


---

### Troubleshooting Let's Encrypt Validation Errors

1. **Confirm DNS Resolution and Public Reachability:** 2 min.
Verify your domain points directly to this server's public IP (not a stale IP or blocked proxy):

```bash
dig +short A webapp4.com
curl -sS https://api.ipify.org

```

*Verification:* Both commands return the same public IPv4 address for your server.


2. **Test Port 80 and ACME Challenge Routing:** 2 min.
Let's Encrypt validates HTTP-01 challenges over **port 80**. Confirm port 80 is open in your firewall (`sudo ufw status` / cloud security group) and that `.well-known` is not blocked:

```bash
sudo nginx -t && sudo systemctl reload nginx
curl -I http://you.com/.well-known/acme-challenge/test

```

If your `location ~ /\.(?!well-known)` rule is active, requests to `/.well-known/acme-challenge/...` are allowed through; if you use `try_files $uri $uri/ /index.php?$args;`, make sure no catch-all rule intercepts challenge files before Certbot handles them.
*Verification:* `sudo nginx -t` reports `syntax is ok` and `test is successful`, and `curl` receives an HTTP response from Nginx (not a connection timeout or refusal).


3. **Re-Run Certbot with Verbose or Test Flags:** 2 min.
Run Certbot against your domain using `--nginx` (or `--webroot -w /usr/share/nginx/xxxxx` if needed), adding `--test-cert` while iterating so you do not hit production rate limits:

```bash
sudo certbot --nginx --test-cert -d webapp4.com

```

*Verification:* Certbot completes with `Congratulations!` and writes certificate files under `/etc/letsencrypt/live/[your-domain.com/](https://webapp4.com/)`.
