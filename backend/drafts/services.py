"""
Legal document drafting service using LLM.
"""
import openai
from django.conf import settings
from typing import Dict, List, Optional


def get_openai_client():
    """Get OpenAI client."""
    openai.api_key = settings.OPENAI_API_KEY
    return openai


# Draft templates and prompts
DRAFT_TEMPLATES = {
    'NOTICE': {
        'system': """You are an expert Indian legal drafter specializing in legal notices.
        Draft professional, legally sound notices that are clear, precise, and follow Indian legal conventions.
        Include proper formatting, sections, and legal language.""",
        'user_template': """Draft a legal notice for the following situation:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Proper heading with parties
- Clear statement of facts
- Legal basis (relevant sections/acts)
- Demand/relief sought
- Time limit for compliance
- Consequences of non-compliance
- Proper closing"""
    },
    'PETITION': {
        'system': """You are an expert Indian legal drafter specializing in petitions and court filings.
        Draft professional petitions that follow proper legal format, include all necessary sections,
        and cite relevant laws and precedents.""",
        'user_template': """Draft a legal petition for the following:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Court details
- Parties (Petitioner vs Respondent)
- Jurisdiction
- Facts of the case
- Legal grounds
- Prayer/Relief sought
- Verification clause"""
    },
    'AFFIDAVIT': {
        'system': """You are an expert Indian legal drafter specializing in affidavits.
        Draft proper affidavits with correct format, verification clauses, and legal language.""",
        'user_template': """Draft an affidavit for:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Proper heading
- Deponent details
- Statement of facts
- Verification clause
- Date and signature placeholders"""
    },
    'RTI': {
        'system': """You are an expert in drafting RTI (Right to Information) requests under the RTI Act, 2005.
        Draft clear, specific RTI requests that comply with the Act.""",
        'user_template': """Draft an RTI request for:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Proper RTI Act reference
- Clear information sought
- Specific questions
- Fee payment mention
- Proper format"""
    },
    'SUMMARY': {
        'system': """You are an expert legal analyst. Create comprehensive case summaries
        that extract key legal principles, facts, arguments, and judgments.""",
        'user_template': """Create a legal case summary for:
        
Context: {context}

Include:
- Case title and parties
- Key facts
- Issues involved
- Arguments (Petitioner vs Respondent)
- Statutes and sections
- Judgment summary
- Ratio decidendi
- Important precedents cited"""
    },
    'REPLY': {
        'system': """You are an expert legal drafter specializing in replies to legal notices.
        Draft professional, legally sound replies that address all points raised.""",
        'user_template': """Draft a reply to a legal notice:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Acknowledgment of notice
- Response to each allegation
- Legal defenses
- Counter-arguments
- Proper closing"""
    },
    'COUNTER_AFFIDAVIT': {
        'system': """You are an expert in drafting counter-affidavits for Indian courts.
        Draft proper counter-affidavits that respond to original affidavits.""",
        'user_template': """Draft a counter-affidavit:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Response to each paragraph
- Denials and admissions
- Additional facts
- Verification clause"""
    },
    'CONTRACT': {
        'system': """You are an expert contract drafter specializing in Indian contract law.
        Draft clear, legally sound contracts following Indian Contract Act, 1872.""",
        'user_template': """Draft a contract for:
        
Context: {context}

Tone: {tone}
Language: {language}

Include:
- Parties
- Recitals
- Terms and conditions
- Consideration
- Breach and remedies
- Dispute resolution
- Governing law"""
    },
    'OPINION': {
        'system': """You are a senior legal advisor. Draft comprehensive legal opinions
        that analyze legal issues, cite relevant laws, and provide recommendations.""",
        'user_template': """Draft a legal opinion on:
        
Context: {context}

Include:
- Issue analysis
- Relevant laws and sections
- Case law references
- Legal reasoning
- Conclusion and recommendations"""
    },
}


def generate_draft(
    draft_type: str,
    context: str,
    tone: str = 'FORMAL',
    language: str = 'English',
    related_documents: Optional[List[Dict]] = None,
    additional_instructions: Optional[str] = None
) -> Dict[str, any]:
    """Generate a legal draft using LLM."""
    client = get_openai_client()
    
    if draft_type not in DRAFT_TEMPLATES:
        raise ValueError(f"Unknown draft type: {draft_type}")
    
    template = DRAFT_TEMPLATES[draft_type]
    system_prompt = template['system']
    user_prompt = template['user_template'].format(
        context=context,
        tone=tone,
        language=language
    )
    
    # Add related document context if provided
    if related_documents:
        doc_context = "\n\nRelevant information from related documents:\n"
        for doc in related_documents:
            doc_context += f"- {doc.get('title', 'Document')}: {doc.get('summary', '')[:500]}\n"
        user_prompt += doc_context
    
    if additional_instructions:
        user_prompt += f"\n\nAdditional Instructions: {additional_instructions}"
    
    try:
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7,
            max_tokens=3000
        )
        
        content = response.choices[0].message.content
        
        # Extract citations if any
        citations = []
        # Simple citation extraction (can be enhanced)
        import re
        section_pattern = r'Section\s+(\d+)\s+(?:of\s+)?([A-Z\s]+(?:Act|Code))?'
        sections = re.findall(section_pattern, content, re.IGNORECASE)
        citations = [f"Section {s[0]} {s[1] if s[1] else ''}".strip() for s in sections]
        
        return {
            'content': content,
            'citations': citations,
        }
    except Exception as e:
        raise Exception(f"Failed to generate draft: {str(e)}")


def summarize_document(document_text: str, summary_type: str = 'COMPREHENSIVE') -> Dict[str, any]:
    """Generate legal document summary."""
    client = get_openai_client()
    
    summary_prompts = {
        'ISSUE_WISE': """Summarize this legal document by extracting and organizing all legal issues discussed.
        For each issue, provide:
        - Issue statement
        - Relevant facts
        - Arguments presented
        - Legal principles applied
        - Outcome/Decision""",
        
        'ACT_WISE': """Summarize this legal document by organizing it according to the Acts and statutes mentioned.
        For each Act:
        - Act name
        - Sections cited
        - How they apply
        - Relevant case law""",
        
        'ARGUMENT_WISE': """Summarize this legal document by extracting arguments from both sides:
        - Petitioner/Appellant arguments
        - Respondent arguments
        - Court's analysis of each argument
        - Which arguments were accepted/rejected""",
        
        'JUDGMENT_WISE': """Summarize the judgment portion of this legal document:
        - Court's reasoning
        - Legal principles established
        - Ratio decidendi
        - Obiter dicta
        - Final order/relief granted""",
        
        'COMPREHENSIVE': """Provide a comprehensive summary of this legal document including:
        - Case title and parties
        - Key facts
        - Issues involved
        - Arguments (both sides)
        - Statutes and sections
        - Judgment summary
        - Ratio decidendi
        - Important precedents"""
    }
    
    prompt = summary_prompts.get(summary_type, summary_prompts['COMPREHENSIVE'])
    
    try:
        response = client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert legal analyst specializing in Indian law."},
                {"role": "user", "content": f"{prompt}\n\nDocument:\n{document_text[:8000]}"}
            ],
            temperature=0.3,
            max_tokens=2000
        )
        
        return {
            'summary': response.choices[0].message.content,
            'summary_type': summary_type,
        }
    except Exception as e:
        raise Exception(f"Failed to generate summary: {str(e)}")

