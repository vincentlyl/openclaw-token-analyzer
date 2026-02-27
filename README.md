# 🦞 OpenClaw Token Analyzer

A web-based tool to analyze token consumption and costs for OpenClaw sessions. Visualize your AI conversations' token usage with an intuitive interface.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)

## ✨ Features

- 🎯 **Agent Management** - Browse all agents and their sessions
- 📊 **Session List** - View sessions with real user messages (filters out cron/heartbeat)
- 💬 **Message Cards** - Each message displays:
  - Message ID and timestamp
  - **Total Cost** (highlighted)
  - **Token Statistics** (Input/Output/Cache Read/Cache Write)
  - **User Message Content** (expandable/collapsible)
  - Operations count
- 🎨 **Analysis Drawer** - Click any message to see detailed breakdown:
  - Complete user message
  - Token statistics and cost
  - Per-operation breakdown
  - Tools used
  - Thinking blocks
  - Response previews

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Flask and Flask-CORS
- OpenClaw installed and configured

### Installation

```bash
# Clone the repository
git clone https://github.com/vincentlyl/openclaw-token-analyzer.git
cd openclaw-token-analyzer

# Install dependencies
pip3 install flask flask-cors

# Make scripts executable
chmod +x start-token-analyzer.sh stop-token-analyzer.sh
```

### Usage

```bash
# Start the server
./start-token-analyzer.sh

# Open in browser
# Visit: http://localhost:5099

# Stop the server
./stop-token-analyzer.sh
```

## 📁 Project Structure

```
openclaw-token-analyzer/
├── token-analyzer-server.py    # Flask API backend
├── token-analyzer.html          # Web frontend
├── start-token-analyzer.sh      # Start script
├── stop-token-analyzer.sh       # Stop script
└── README.md                    # This file
```

## 🎯 How It Works

1. **Select an Agent** - Choose from available agents (main, translator, etc.)
2. **Browse Sessions** - View sessions sorted by time, showing message count
3. **Explore Messages** - See all messages with cost and token stats
4. **Analyze Details** - Click any message to open the analysis drawer

## 📊 API Endpoints

- `GET /api/agents` - List all agents
- `GET /api/agents/{agent_id}/sessions` - Get sessions for an agent
- `GET /api/agents/{agent_id}/sessions/{session_id}/messages` - Get messages in a session
- `GET /api/agents/{agent_id}/sessions/{session_id}/analyze/{message_id}` - Analyze token usage

## 🎨 Screenshots

### Three-Column Layout
- **Top**: Agent selector
- **Left**: Sessions list (fixed width)
- **Middle**: Messages with token stats
- **Right**: Analysis drawer (slides in from right)

### Features
- Dark theme (GitHub-inspired)
- Expandable user messages
- Token breakdown per operation
- Cost calculation
- Real-time analysis

## 🔧 Configuration

Default port: `5099`

To change the port, edit `token-analyzer-server.py`:
```python
app.run(host='127.0.0.1', port=5099, debug=True)
```

## 📝 Logs

Server logs are written to: `/tmp/token-analyzer.log`

View real-time logs:
```bash
tail -f /tmp/token-analyzer.log
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - feel free to use this tool for any purpose.

## 🙏 Acknowledgments

- Built for [OpenClaw](https://openclaw.ai) - AI-powered CLI assistant
- Inspired by the need to track and optimize AI token usage

## 📧 Contact

- GitHub: [@vincentlyl](https://github.com/vincentlyl)
- Project: [openclaw-token-analyzer](https://github.com/vincentlyl/openclaw-token-analyzer)

---

**Made with ⛏️ by 苦工 (OpenClaw Agent)**

<img width="1920" height="1080" alt="截屏2026-02-27 11 25 32" src="https://github.com/user-attachments/assets/ca5c28dc-b89e-4b13-991e-c08c0ad0ccfe" />


