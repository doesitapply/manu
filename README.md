# JesterGPT - Private Legal AI Assistant

JesterGPT is a private AI assistant focused on legal information, built using OpenManus, Streamlit, and OpenAI. This application provides a user-friendly interface for interacting with an AI that can assist with legal questions and information, all while maintaining your privacy.

## ⚠️ Legal Disclaimer

**JesterGPT is NOT a substitute for professional legal advice.**

The information provided by this AI assistant is for general informational purposes only. It does not constitute legal advice, and no attorney-client relationship is created by using this service. Always consult with a qualified legal professional for specific legal matters.

## 🚀 Features

- **Privacy-First Design**
  - Local-Only Mode that operates completely offline
  - End-to-end encryption for stored conversations
  - Automatic anonymization of personal information
  - Configurable data retention policies
  - Complete data purging capability

- **Interactive Interface**
  - Chaotic and enigmatic personality
  - Adjustable "chaos level" for personality customization
  - Easter eggs and hidden features
  - Conversation history management
  - Dark, mysterious UI design

- **Robust AI Processing**
  - Primary AI processing using OpenManus (when not in Local-Only Mode)
  - Fallback to OpenAI's GPT-4 when needed
  - Local rule-based processing for complete privacy
  - Comprehensive error handling and logging

## 📋 Prerequisites

- Python 3.8 or higher
- OpenAI API key (optional, not needed for Local-Only Mode)
- Internet connection for API calls (not needed for Local-Only Mode)

## 🔧 Installation

### Standard Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/yourusername/jestergpt.git
   cd jestergpt
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   Then edit the `.env` file to add your OpenAI API key (optional for Local-Only Mode).

### Privacy-First Installation

For a privacy-focused setup, use the provided installation script:

```bash
chmod +x install-private.sh
./install-private.sh
```

This script will:
- Create a virtual environment
- Install all dependencies
- Set up privacy-first configurations
- Create a secure data directory
- Download necessary NLTK resources

## 🏃‍♂️ Running JesterGPT

Start the Streamlit app:
```bash
streamlit run app.py
```

The application will be available at http://localhost:8501

## 🔒 Privacy Features

### Local-Only Mode

JesterGPT includes a Local-Only Mode that:
- Processes all requests completely on your local machine
- Doesn't make any calls to OpenAI, OpenManus, or any other external APIs
- Uses a rule-based system to generate responses about common legal topics
- Can operate entirely offline without internet connectivity

For detailed information about Local-Only Mode, see [LOCAL_MODE.md](LOCAL_MODE.md).

### Data Protection

- **End-to-End Encryption**: All stored conversations are encrypted using Fernet symmetric encryption
- **Automatic Anonymization**: Personal information in user inputs is detected and redacted
- **Configurable Data Retention**: Set how long conversation data is kept (1-30 days)
- **Complete Data Purging**: Delete all stored data with a single click

## 🌐 Deployment Options

### Railway

1. Create a Railway account at https://railway.app/
2. Install the Railway CLI:
   ```bash
   npm i -g @railway/cli
   ```
3. Login to Railway:
   ```bash
   railway login
   ```
4. Initialize your project:
   ```bash
   railway init
   ```
5. Add your environment variables in the Railway dashboard
6. Deploy your application:
   ```bash
   railway up
   ```

### AWS

1. Create an AWS account if you don't have one
2. Install the AWS CLI and configure it with your credentials
3. Create an Elastic Beanstalk application:
   ```bash
   eb init -p python-3.8 jestergpt
   ```
4. Create an environment:
   ```bash
   eb create jestergpt-env
   ```
5. Set environment variables:
   ```bash
   eb setenv OPENAI_API_KEY=your_api_key_here
   ```
6. Deploy your application:
   ```bash
   eb deploy
   ```

## 📁 Project Structure

- `app.py` - Streamlit web interface
- `main.py` - Core logic for AI processing
- `privacy_config.py` - Privacy management functionality
- `requirements.txt` - Python dependencies
- `.env` - Environment variables (not tracked in git)
- `.env.example` - Template for environment variables
- `install-private.sh` - Privacy-first installation script
- `LOCAL_MODE.md` - Documentation for Local-Only Mode

## 🔍 Easter Eggs

JesterGPT includes several hidden features and responses. Try asking about:
- "loopholes"
- "chaos"
- "matrix"
- "jester"
- "secrets"

## 🔒 Security Considerations

- Never commit your `.env` file with API keys to version control
- Consider implementing user authentication for production deployments
- Regularly audit and update dependencies for security patches
- Implement rate limiting to prevent API abuse
- Consider data encryption for sensitive information
- For maximum privacy, run JesterGPT on an air-gapped machine

## 🛠️ Troubleshooting

### Common Issues

1. **OpenManus Installation Issues**
   - Ensure you have the correct version of Python
   - Try installing with `pip install --extra-index-url https://your-index-url openmanus`

2. **NLTK Download Errors**
   - Manually download NLTK data:
     ```python
     import nltk
     nltk.download('all')
     ```

3. **API Key Issues**
   - Verify your API key is correctly set in the `.env` file
   - Check for any spaces or extra characters in the key
   - Remember that API keys are not needed for Local-Only Mode

4. **Encryption Issues**
   - If you encounter encryption errors, check the permissions on the `.encryption_key` file
   - If the key is corrupted, delete it and restart JesterGPT to generate a new key

## 📝 License

[Specify your license here]

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

[Your contact information] 