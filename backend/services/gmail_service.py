from fastapi import APIRouter, HTTPException
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage
from langchain.chains import LLMChain
from typing import List, Dict, Any
from dotenv import load_dotenv
import os
from datetime import datetime
import json

router = APIRouter()
load_dotenv()

class EmailAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Email classification prompt
        self.classifier_prompt = ChatPromptTemplate.from_template("""
        Classify this email as one of: urgent, important, informational, or spam
        
        Email Details:
        From: {sender}
        Subject: {subject}
        Body: {body}
        
        Return only the classification and confidence (0-1):
        Classification: 
        Confidence: 
        """)
        
        # Email summarization prompt
        self.summarizer_prompt = ChatPromptTemplate.from_template("""
        Summarize this email in 1-2 sentences. Include key action items if any.
        
        Email:
        From: {sender}
        Subject: {subject}
        Body: {body}
        
        Summary:
        """)
        
        # Response generation prompt
        self.response_prompt = ChatPromptTemplate.from_template("""
        Generate 3 response options for this email:
        1) Professional formal
        2) Friendly casual  
        3) Brief acknowledgment
        
        Original Email:
        From: {sender}
        Subject: {subject}
        Body: {body}
        
        Context: {summary}
        
        Responses:
        1. Formal:
        2. Casual:
        3. Brief:
        """)
        
        # Create chains
        self.classifier_chain = LLMChain(llm=self.llm, prompt=self.classifier_prompt)
        self.summarizer_chain = LLMChain(llm=self.llm, prompt=self.summarizer_prompt)
        self.response_chain = LLMChain(llm=self.llm, prompt=self.response_prompt)
    
    def classify_email(self, email_data: Dict) -> Dict:
        """Classify email importance and urgency"""
        try:
            result = self.classifier_chain.run(
                sender=email_data['sender'],
                subject=email_data['subject'],
                body=email_data['body'][:1000]  # Limit body length
            )
            
            # Parse the result (simple parsing for MVP)
            lines = result.strip().split('\n')
            classification = lines[0].replace('Classification:', '').strip()
            confidence = lines[1].replace('Confidence:', '').strip()
            
            return {
                'classification': classification,
                'confidence': float(confidence) if confidence.replace('.', '').isdigit() else 0.8
            }
        except Exception as e:
            return {'classification': 'informational', 'confidence': 0.5}
    
    def summarize_email(self, email_data: Dict) -> str:
        """Generate email summary"""
        try:
            summary = self.summarizer_chain.run(
                sender=email_data['sender'],
                subject=email_data['subject'],
                body=email_data['body'][:1500]
            )
            return summary.replace('Summary:', '').strip()
        except Exception as e:
            return f"Email from {email_data['sender']} about {email_data['subject']}"
    
    def generate_responses(self, email_data: Dict, summary: str) -> List[str]:
        """Generate response options"""
        try:
            responses = self.response_chain.run(
                sender=email_data['sender'],
                subject=email_data['subject'],
                body=email_data['body'][:1000],
                summary=summary
            )
            
            # Parse responses (simple parsing for MVP)
            lines = responses.split('\n')
            response_list = []
            for line in lines:
                if line.strip().startswith(('1.', '2.', '3.')):
                    response_list.append(line.split(':', 1)[1].strip())
            
            return response_list if len(response_list) == 3 else [
                "Thank you for your email. I'll review and respond shortly.",
                "Thanks! Let me get back to you on this.",
                "Received, thanks."
            ]
        except Exception as e:
            return [
                "Thank you for your email. I'll review and respond shortly.",
                "Thanks! Let me get back to you on this.", 
                "Received, thanks."
            ]
    
    def process_email(self, email_data: Dict) -> Dict:
        """Process single email through the agent pipeline"""
        # Step 1: Classify
        classification_result = self.classify_email(email_data)
        
        # Step 2: Summarize
        summary = self.summarize_email(email_data)
        
        # Step 3: Generate responses
        responses = self.generate_responses(email_data, summary)
        
        return {
            'id': email_data.get('id', 'unknown'),
            'sender': email_data['sender'],
            'subject': email_data['subject'],
            'summary': summary,
            'classification': classification_result['classification'],
            'confidence': classification_result['confidence'],
            'responses': responses,
            'processed_at': datetime.now().isoformat()
        }

# Initialize the agent
email_agent = EmailAgent()

# Mock data for testing (replace with Gmail API later)
MOCK_EMAILS = [
    {
        'id': '1',
        'sender': 'boss@company.com',
        'subject': 'Urgent: Project deadline moved up',
        'body': 'Hi, we need to move the project deadline from next Friday to this Wednesday. Can you confirm if this is feasible with your current workload? Let me know ASAP.',
        'timestamp': '2025-08-04T10:30:00Z'
    },
    {
        'id': '2', 
        'sender': 'newsletter@techcrunch.com',
        'subject': 'Daily Tech News',
        'body': 'Here are today\'s top tech stories: AI breakthrough, new startup funding, and more...',
        'timestamp': '2025-08-04T09:00:00Z'
    },
    {
        'id': '3',
        'sender': 'client@example.com',
        'subject': 'Meeting follow-up',
        'body': 'Thank you for the great meeting yesterday. As discussed, I\'m attaching the requirements document. Please review and let me know your thoughts by end of week.',
        'timestamp': '2025-08-04T08:15:00Z'
    }
]

@router.get("/unread")
async def get_unread_emails():
    """Get unread emails with AI processing"""
    try:
        processed_emails = []
        for email in MOCK_EMAILS:
            processed_email = email_agent.process_email(email)
            processed_emails.append(processed_email)
        
        return {
            'success': True,
            'count': len(processed_emails),
            'emails': processed_emails
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/respond/{email_id}")
async def generate_response(email_id: str):
    """Generate response for specific email"""
    try:
        # Find email by ID
        email = next((e for e in MOCK_EMAILS if e['id'] == email_id), None)
        if not email:
            raise HTTPException(status_code=404, detail="Email not found")
        
        processed_email = email_agent.process_email(email)
        
        return {
            'success': True,
            'email_id': email_id,
            'responses': processed_email['responses']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search")
async def search_emails(q: str):
    """Search emails by content"""
    try:
        # Simple mock search
        results = []
        for email in MOCK_EMAILS:
            if q.lower() in email['subject'].lower() or q.lower() in email['body'].lower():
                summary = email_agent.summarize_email(email)
                results.append({
                    'id': email['id'],
                    'sender': email['sender'],
                    'subject': email['subject'],
                    'summary': summary
                })
        
        return {
            'success': True,
            'query': q,
            'count': len(results),
            'results': results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))