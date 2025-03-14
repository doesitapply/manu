# JesterGPT Local-Only Mode

## Overview

JesterGPT's Local-Only Mode is a specialized privacy-focused configuration that allows the system to operate entirely on your local machine without sending any data to external APIs. This document explains how Local-Only Mode works and how to use it effectively.

## Features

### Complete Privacy

- **No External API Calls**: When Local-Only Mode is enabled, JesterGPT does not make any calls to OpenAI, OpenManus, or any other external services.
- **No Data Leaves Your System**: All conversations, inputs, and outputs remain entirely on your local machine.
- **Offline Operation**: Can function without an internet connection.

### Enhanced Security

- **End-to-End Encryption**: All stored conversations are encrypted using Fernet symmetric encryption.
- **Anonymization**: Personal identifiers are automatically detected and redacted from inputs.
- **Data Purging**: Easy controls to permanently delete all stored data.

## How It Works

In Local-Only Mode, JesterGPT uses a rule-based fallback system to generate responses instead of querying external AI models. The system:

1. Analyzes the input query for keywords related to legal topics
2. Matches the query to predefined response templates based on the legal domain detected
3. Generates appropriate legal information without external processing
4. Applies the chaotic JesterGPT personality to the response

## Supported Legal Topics

The Local-Only Mode can provide information on the following legal domains:

- Contract Law
- Criminal Law
- Family Law
- Property Law
- Employment Law
- Intellectual Property Law
- Privacy Law
- Constitutional Law

## Limitations

While Local-Only Mode provides maximum privacy, it comes with some limitations:

- **Less Sophisticated Responses**: Without access to large language models, responses are more generic and less tailored to specific questions.
- **Limited Knowledge Base**: Only covers common legal topics and concepts.
- **No Learning Capability**: Cannot improve based on interactions.

## When to Use Local-Only Mode

Consider using Local-Only Mode when:

- Working with highly sensitive or confidential legal information
- Operating in environments with strict data privacy requirements
- Working without reliable internet access
- Concerned about potential data leakage through API interactions

## Setting Up Local-Only Mode

In the JesterGPT sidebar, toggle "Local Only Mode (No External APIs)" to ON

Configure additional privacy settings as needed:
- Enable "Encrypt Stored Data" for additional security
- Enable "Anonymize Personal Information" to automatically redact PII
- Adjust "Data Retention" to automatically purge old conversations

## Best Practices

- Regularly purge stored data using the "Purge All Stored Data" button
- Use a strong system password to protect access to stored conversations
- Consider running JesterGPT on an air-gapped machine for maximum security
- Review the `.encryption_key` file security regularly

## Technical Implementation

Local-Only Mode uses:

- Fernet symmetric encryption (from the cryptography library)
- Regular expression pattern matching for anonymization
- File-based storage with strict permission controls
- UUID-based conversation tracking

For developers looking to extend the Local-Only functionality, see the implementation in `privacy_config.py` and the local response generation logic in `main.py`.

## Easter Eggs

Even in Local-Only Mode, JesterGPT maintains its chaotic and enigmatic personality. Try asking about:

- "loopholes"
- "chaos"
- "matrix"
- "jester"
- "secrets"

## Extending Local-Only Mode

Advanced users can extend the Local-Only Mode by:

1. Adding new legal topics in the `privacy_manager.generate_local_response()` method
2. Enhancing the pattern matching for better topic detection
3. Expanding the response templates with more detailed legal information
4. Implementing more sophisticated local NLP techniques

## Troubleshooting

### Common Issues

1. **Encryption Key Issues**
   - If you encounter encryption errors, check the permissions on the `.encryption_key` file
   - If the key is corrupted, delete it and restart JesterGPT to generate a new key (note: this will make existing encrypted data unreadable)

2. **Performance Issues**
   - Local-Only Mode should be very fast since it doesn't make network calls
   - If you experience slowdowns, check your system resources and consider closing other applications

3. **Missing NLTK Data**
   - If you see errors about missing NLTK resources, run the following in Python:
     ```python
     import nltk
     nltk.download('punkt')
     nltk.download('averaged_perceptron_tagger')
     nltk.download('maxent_ne_chunker')
     nltk.download('words')
     ```

## Privacy Comparison

| Feature | Local-Only Mode | API Mode |
|---------|----------------|----------|
| Data Privacy | Maximum (no data leaves your system) | Limited (data sent to external APIs) |
| Response Quality | Good for general questions | Excellent for specific questions |
| Internet Requirement | None | Required |
| Speed | Fast | Depends on network and API response time |
| Knowledge Base | Limited to predefined topics | Extensive |
| Cost | Free | Depends on API usage |

## Conclusion

Local-Only Mode represents JesterGPT's commitment to privacy and security. While it offers a more limited set of capabilities compared to the full API-connected mode, it provides a completely private environment for exploring legal concepts without any data leaving your system. 