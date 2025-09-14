# Text Selector & AI Assistant

A background Python script that allows you to capture text from anywhere on your screen and send it to ChatGPT for analysis using the latest OpenAI API.

## 🚀 Features

- **Global Hotkeys**: Press `Ctrl+Shift+Q`, `²+²`, or `Alt+²` to activate
- **Smart Text Capture**:
  - Get currently selected text
  - Get full page text
  - Manual text input
- **AI Integration**: Send text to OpenAI's ChatGPT (GPT-4o by default)
- **Custom Prompts**: Add additional instructions or questions
- **Real-time Responses**: View ChatGPT responses in the same window
- **Auto-shutdown**: Automatically terminates after 1 minute
- **Debug Logging**: Comprehensive logging for troubleshooting

## 📦 Quick Setup

### Prerequisites
- Python 3.8+
- Windows OS (for hotkey support)
- OpenAI API key

### Installation

1. **Clone or download this repository**
   ```bash
   git clone https://github.com/yourusername/text-selector-ai.git
   cd text-selector-ai
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API key**
   - Run the script: `python text_selector.py`
   - Click "Configure API Key" in the popup, or
   - Edit `config.json` and add your API key

4. **Start the service**
   ```bash
   python text_selector.py
   # or
   double-click startup.bat
   ```

## 🎯 Usage

1. **Start the background service**
2. **Use hotkeys anywhere**:
   - `Ctrl+Shift+Q` (recommended)
   - `²+²` (double press the ² key)
   - `Alt+²`
3. **Select text capture method**:
   - **Get Selected Text**: Captures highlighted text
   - **Get Full Page**: Captures all text from current window
4. **Add custom instructions** (optional)
5. **Send to ChatGPT** and view responses

## ⚙️ Configuration

### config.json
```json
{
  "openai_api_key": "your-api-key-here",
  "model": "gpt-4o",
  "prompt_template": "Please analyze and explain the following text:\n\n{text}"
}
```

### Environment Variables
- `OPENAI_API_KEY`: Alternative to config.json

## 🏃‍♂️ Auto-Start Setup

**Windows Startup**:
1. Press `Win + R`, type `shell:startup`, press Enter
2. Copy `startup.bat` to the Startup folder
3. Runs automatically on boot

## 🐛 Troubleshooting

- **Check logs**: `text_selector.log`
- **Debug mode**: Set logging level to DEBUG in text_selector.py
- **API issues**: Verify OpenAI API key in config.json
- **Hotkey conflicts**: Try different hotkey combinations

## 📁 Project Structure

```
Harma/
├── text_selector.py      # Main application
├── config.json          # Configuration file
├── requirements.txt     # Python dependencies
├── startup.bat          # Windows startup script
├── README.md           # This file
├── LICENSE             # MIT License
├── .gitignore          # Git ignore rules
└── .github/
    └── workflows/
        └── python-app.yml  # GitHub Actions CI/CD
```

## 🛠️ Development

### Requirements
```
keyboard==0.13.5
pyautogui==0.9.54
pyperclip==1.8.2
openai>=1.107.2
psutil==5.9.6
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Support

- **Issues**: Use GitHub Issues for bug reports
- **Discussions**: GitHub Discussions for questions
- **Logs**: Check `text_selector.log` for debugging

## 🔗 Links

- [OpenAI API Documentation](https://platform.openai.com/docs)
- [GitHub Repository](https://github.com/yourusername/text-selector-ai)
- [Issues](https://github.com/yourusername/text-selector-ai/issues)
