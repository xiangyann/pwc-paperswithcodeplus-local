#!/bin/bash
# MeiliSearch Setup Script for PWC Search Infrastructure
# Frugal DO deployment with production configuration

set -e

echo "🚀 Setting up MeiliSearch on DigitalOcean..."

# Update system
apt update && apt upgrade -y

# Install essential packages
apt install -y curl wget unzip ufw fail2ban

# Configure UFW firewall (secure but allow necessary ports)
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 7700  # MeiliSearch
ufw --force enable

# Create meilisearch user
useradd --system --shell /bin/false --home-dir /var/lib/meilisearch meilisearch
mkdir -p /var/lib/meilisearch
chown meilisearch:meilisearch /var/lib/meilisearch

# Download and install MeiliSearch
MEILI_VERSION="v1.10.1"
wget https://github.com/meilisearch/meilisearch/releases/download/${MEILI_VERSION}/meilisearch-linux-amd64 -O /usr/local/bin/meilisearch
chmod +x /usr/local/bin/meilisearch

# Generate master key for production
MASTER_KEY=$(openssl rand -base64 32)
echo "Master Key: $MASTER_KEY" > /var/lib/meilisearch/master_key.txt
chown meilisearch:meilisearch /var/lib/meilisearch/master_key.txt
chmod 600 /var/lib/meilisearch/master_key.txt

# Create MeiliSearch configuration
cat > /etc/meilisearch.toml << EOF
# MeiliSearch Configuration for PWC
db_path = "/var/lib/meilisearch/data"
env = "production"
http_addr = "0.0.0.0:7700"
master_key = "$MASTER_KEY"
no_analytics = true
http_payload_size_limit = "100MB"
log_level = "INFO"
max_indexing_memory = "2GB"
max_indexing_threads = 2
dump_dir = "/var/lib/meilisearch/dumps"
snapshot_dir = "/var/lib/meilisearch/snapshots"
schedule_snapshot = 3600
EOF

chown meilisearch:meilisearch /etc/meilisearch.toml

# Create systemd service
cat > /etc/systemd/system/meilisearch.service << EOF
[Unit]
Description=MeiliSearch
After=network.target

[Service]
Type=simple
User=meilisearch
Group=meilisearch
ExecStart=/usr/local/bin/meilisearch --config-file-path /etc/meilisearch.toml
Restart=on-failure
RestartSec=3
StandardOutput=journal
StandardError=journal
SyslogIdentifier=meilisearch
KillMode=mixed
KillSignal=SIGTERM

[Install]
WantedBy=multi-user.target
EOF

# Create data directory
mkdir -p /var/lib/meilisearch/{data,dumps,snapshots}
chown -R meilisearch:meilisearch /var/lib/meilisearch/

# Start and enable MeiliSearch
systemctl daemon-reload
systemctl enable meilisearch
systemctl start meilisearch

# Wait for MeiliSearch to start
sleep 10

# Check if MeiliSearch is running
if systemctl is-active --quiet meilisearch; then
    echo "✅ MeiliSearch installed and running successfully!"
    echo "🔑 Master Key: $MASTER_KEY"
    echo "🌐 Endpoint: http://$(curl -s ifconfig.me):7700"
    echo "📁 Data path: /var/lib/meilisearch/data"
    echo "💾 Config: /etc/meilisearch.toml"
    
    # Test basic connectivity
    curl -s "http://localhost:7700/health" || echo "⚠️  Health check failed"
else
    echo "❌ MeiliSearch failed to start"
    journalctl -u meilisearch --no-pager -n 20
    exit 1
fi

echo "🎉 MeiliSearch setup complete!"
echo "Next steps:"
echo "1. Configure your local environment with the master key"
echo "2. Create search indexes for PWC data"
echo "3. Set up incremental data synchronization"
