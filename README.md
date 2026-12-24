# Vriddhi Constructions Website

A Flask web application for Vriddhi Constructions & Civil Consultancy, deployed on an Ubuntu server using Gunicorn and Nginx.

## 1. Local Setup (macOS)

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install flask gunicorn
   ```

3. **Run locally:**
   ```bash
   python app.py
   ```
   Visit `http://127.0.0.1:5000` in your browser.

## 2. GitHub & SSH Key Setup

1. **Generate SSH keys** on both the local machine and the Ubuntu server:
   ```bash
   ssh-keygen -t ed25519 -C "your_email@example.com"
   ```

2. **Add the public keys** (`~/.ssh/id_ed25519.pub`) to GitHub under **Settings → SSH and GPG keys**.

3. **Verify authentication:**
   ```bash
   ssh -T git@github.com
   ```

4. **Initialize and push the project to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin git@github.com:hithaavinash/vriddhi_website.git
   git push -u origin main
   ```

## 3. Ubuntu Server Provisioning

1. **Create a non-root `sudo` user and configure UFW firewall:**
   ```bash
   adduser hitha
   usermod -aG sudo hitha
   ufw allow OpenSSH
   ufw enable
   ```

2. **Install system packages:**
   ```bash
   sudo apt update
   sudo apt install -y python3-pip python3-venv git nginx
   ```

3. **Clone the repository and set up the virtual environment:**
   ```bash
   sudo mkdir -p /var/www
   sudo chown -R hitha:hitha /var/www
   cd /var/www
   git clone git@github.com:hithaavinash/vriddhi_website.git
   cd vriddhi_website

   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   deactivate
   ```

## 4. Production Deployment (Gunicorn + Nginx)

1. **Create systemd service** (`/etc/systemd/system/vriddhi.service`):
   ```ini
   [Unit]
   Description=Gunicorn instance to serve vriddhi_website
   After=network.target

   [Service]
   User=hitha
   Group=www-data
   WorkingDirectory=/var/www/vriddhi_website
   Environment="PATH=/var/www/vriddhi_website/venv/bin"
   Environment="SECRET_KEY=<long-random-string>"
   Environment="SMTP_USER=constructionsvriddhi@gmail.com"
   Environment="SMTP_PASSWORD=<gmail-app-password>"
   ExecStart=/var/www/vriddhi_website/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 app:app

   [Install]
   WantedBy=multi-user.target
   ```

2. **Enable and start Gunicorn:**
   ```bash
   sudo systemctl start vriddhi
   sudo systemctl enable vriddhi
   ```

3. **Create Nginx reverse proxy** (`/etc/nginx/sites-available/vriddhi`):
   ```nginx
   server {
       listen 80;
       server_name 139.84.156.51;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host \$host;
           proxy_set_header X-Real-IP \$remote_addr;
       }
   }
   ```

4. **Activate the site and allow HTTP/HTTPS traffic:**
   ```bash
   sudo ln -s /etc/nginx/sites-available/vriddhi /etc/nginx/sites-enabled
   sudo rm -f /etc/nginx/sites-enabled/default
   sudo nginx -t
   sudo systemctl restart nginx
   sudo ufw allow 'Nginx Full'
   ```

## 5. Deploying Future Updates

1. **Push changes from local machine:**
   ```bash
   git add .
   git commit -m "Update description"
   git push
   ```

2. **Pull and restart on the server:**
   ```bash
   cd /var/www/vriddhi_website
   git pull
   sudo systemctl restart vriddhi
   ```

## 6. Contact-form emails

Enquiries from `/contact` are saved to `instance/enquiries.jsonl` **and** emailed to
`constructionsvriddhi@gmail.com` (override with `MAIL_TO`). Sending uses Gmail SMTP and needs:

| Variable | Value |
|---|---|
| `SMTP_USER` | the Gmail address that sends the mail |
| `SMTP_PASSWORD` | a Gmail **App Password** (not the normal password) |
| `SMTP_HOST` / `SMTP_PORT` | optional, default `smtp.gmail.com` / `587` |
| `MAIL_TO` | optional, default the company email |

Create an App Password: Google Account -> Security -> turn on 2-Step Verification ->
App passwords. Then add the variables to the systemd unit and run
`sudo systemctl daemon-reload && sudo systemctl restart vriddhi`.
Without them the enquiry is still saved, and a warning is written to the service log
(`journalctl -u vriddhi`). Outbound port 587 must be open on the server.



## 7. After any changes in the code :
1. Connect to Your Server (From Your MacBook)

```
ssh hitha@139.84.156.51
```

2. Pull the Changes and Restart the App

Run these commands in your hitha@hitha-server terminal:
```
cd /var/www/vriddhi_website
git pull
sudo systemctl restart vriddhi
```

3. Verify It's Running

Check that the Gunicorn service restarted cleanly without errors:
```
sudo systemctl status vriddhi
```
