import json
import PyPDF2
import google.generativeai as genai
import openai
from anthropic import Anthropic
from groq import Groq

def extract_text(file_obj, filename: str) -> str:
    """
    Extracts text from PDF or TXT files for AI processing.
    
    Args:
        file_obj: The file-like object from Streamlit uploader.
        filename (str): The name of the file to determine format.
        
    Returns:
        str: Extracted text content.
    """
    if filename.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(file_obj)
        text = ""
        for page in pdf_reader.pages:
            if page.extract_text():
                text += page.extract_text() + "\n"
        return text
    elif filename.endswith('.txt'):
        return file_obj.read().decode('utf-8')
    else:
        raise ValueError(f"Unsupported file format: {filename}")

def _get_prompt(text: str, num_qs: int, difficulty: str, q_types: list) -> str:
    """
    Constructs a master pedagogical prompt focused on conceptual synthesis and deep understanding.
    """
    prompt = f"""
You are an expert Senior Educational Architect. Your task is to generate {num_qs} high-fidelity study questions based on the provided material.

Difficulty Target: {difficulty}
Required Modalities: {', '.join(q_types)}

Pedagogical Directives:
1. FOCUS ON SYNTHESIS: Questions must test the relationship between concepts, not just isolated facts.
2. PLIABLE DISTRACTORS: For MCQs, ensure wrong answers represent common 'Reasoning Traps' related to the topic.
3. ACTIVE RECALL: Phrase questions to force the student to mentally reconstruct the information.
4. EXPLANATION DEPTH: Provide explanations that link the answer back to first principles.

The output MUST be a valid JSON array of objects.
Each object must follow this exact schema:
{{
  "question": "The question text (must be challenging and clear)",
  "type": "mcq" | "true_false" | "short_answer" | "fill_in_the_blanks",
  "difficulty": "{difficulty.lower()}",
  "options": ["A", "B", "C", "D"], // For MCQ only
  "answer": "The correct answer",
  "explanation": "A deep, first-principles explanation of the logic behind the correct answer."
}}

Source Material:
{text}
"""
    return prompt

def generate_questions(text, num_qs, difficulty, q_types, provider, api_key):
    prompt = _get_prompt(text, num_qs, difficulty, q_types)
    raw_response = ""
    
    if provider == "Google Gemini":
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-pro')
        response = model.generate_content(prompt)
        raw_response = response.text
        
    elif provider == "OpenAI":
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        raw_response = response.choices[0].message.content
        
    elif provider == "Anthropic":
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=2000,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}]
        )
        raw_response = response.content[0].text
        
    elif provider == "Groq":
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        raw_response = response.choices[0].message.content
    
    else:
        raise ValueError(f"Unknown provider: {provider}")

    # Clean the response in case of markdown formatting
    raw_response = raw_response.strip()
    if raw_response.startswith("```json"):
        raw_response = raw_response[7:]
    elif raw_response.startswith("```"):
        raw_response = raw_response[3:]
    if raw_response.endswith("```"):
        raw_response = raw_response[:-3]
        
    try:
        data = json.loads(raw_response.strip())
        return data
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse AI response as JSON: {raw_response}") from e

def analyze_mistake(question: str, correct_answer: str, user_answer: str, topic: str, provider: str, api_key: str) -> str:
    """
    Performs a senior-level diagnostic 'Reasoning Gap Analysis'.
    """
    prompt = f"""
    You are a Senior AI Mastery Coach. A student has failed to answer a question correctly.
    Perform a 'First Principles Reasoning Gap Analysis'.
    
    Topic: {topic}
    Question: {question}
    Correct Answer: {correct_answer}
    Student's Wrong Answer: {user_answer}
    
    Diagnostic Objectives:
    1. THE GAP: Identify exactly which mental model the student is missing or misapplying.
    2. THE LOGIC: Explain the correct reasoning path using first principles.
    3. THE ANCHOR: Provide a high-impact 'Memory Anchor' (analogy, mnemonic, or visualization).
    4. ENCOURAGEMENT: Maintain a firm but supportive high-performance coaching tone.
    
    Output Format:
    Clear, structured plain text analysis (max 3 concise paragraphs).
    """
    
    if provider == "Google Gemini":
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-pro')
        response = model.generate_content(prompt)
        return response.text
    elif provider == "OpenAI":
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": prompt}])
        return response.choices[0].message.content
    elif provider == "Anthropic":
        client = Anthropic(api_key=api_key)
        response = client.messages.create(model="claude-3-haiku-20240307", max_tokens=1000, messages=[{"role": "user", "content": prompt}])
        return response.content[0].text
    elif provider == "Groq":
        client = Groq(api_key=api_key)
        response = client.chat.completions.create(model="llama-3.3-70b-versatile", messages=[{"role": "user", "content": prompt}])
        return response.choices[0].message.content
    return "Could not analyze mistake at this time."
