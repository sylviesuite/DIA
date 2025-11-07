"""
Generator module - Handles LLM interaction to generate defensive checks
"""
from typing import List
import anthropic


PROMPT_TEMPLATE = """You are generating defensive instrumentation for a Python function.

Given:
- Function name: {func_name}
- Intent: {intent}

Return ONLY assertions and logging lines, one per line.

Constraints:
- Use ONLY assertions (assert ...) and logging calls (logging.debug/info/warning).
- No control flow, no returns/raises, no imports.
- Do not reference names that don't exist at function entry unless they are literals or clearly parameters.
- Prefix each line with either "# PRECHECK:" (for entry checks) or "# POSTCHECK:" (for post-return checks).

Format:
# PRECHECK: <why>
assert <condition>, "<message>"
# PRECHECK: <why>
logging.debug("<msg>", extra={{"key": value}})
# POSTCHECK: <why>
assert <condition>, "<message>"

Example output:
# PRECHECK: Validate price is positive
assert price > 0, "Price must be positive"
# PRECHECK: Log function entry
logging.debug("Calculating discount", extra={{"price": price, "discount": discount_percent}})
# POSTCHECK: Ensure result is non-negative
assert result >= 0, "Result cannot be negative"
"""


def extract_function_intent(code: str, func_name: str) -> str:
    """
    Extract function intent from docstring or signature.
    Simple heuristic - looks for the function and its docstring.
    """
    lines = code.split('\n')
    intent_parts = []
    
    # Find function definition
    for i, line in enumerate(lines):
        if f'def {func_name}(' in line or f'async def {func_name}(' in line:
            intent_parts.append(line.strip())
            
            # Look for docstring in next few lines
            for j in range(i + 1, min(i + 10, len(lines))):
                stripped = lines[j].strip()
                if stripped.startswith('"""') or stripped.startswith("'''"):
                    # Found docstring
                    quote = '"""' if '"""' in stripped else "'''"
                    doc_line = stripped
                    
                    # Multi-line docstring
                    if doc_line.count(quote) == 1:
                        for k in range(j + 1, len(lines)):
                            doc_line += " " + lines[k].strip()
                            if quote in lines[k]:
                                break
                    
                    # Clean up docstring
                    doc_line = doc_line.replace('"""', '').replace("'''", '').strip()
                    intent_parts.append(doc_line)
                    break
                elif stripped and not stripped.startswith('#'):
                    # Hit code, stop looking
                    break
            break
    
    return ' '.join(intent_parts) if intent_parts else f"Function: {func_name}"


def generate_checks(code: str, func_name: str, api_key: str, model: str = "claude-3-5-sonnet-latest") -> List[str]:
    """
    Generate defensive checks using Anthropic API.
    
    Args:
        code: Python source code
        func_name: Name of function to instrument
        api_key: Anthropic API key
        model: Model to use
        
    Returns:
        List of check lines (including comments)
    """
    client = anthropic.Anthropic(api_key=api_key)
    
    # Extract function intent
    intent = extract_function_intent(code, func_name)
    
    # Build prompt
    prompt = PROMPT_TEMPLATE.format(
        func_name=func_name,
        intent=intent
    )
    
    # Call API
    message = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    
    # Extract response
    response_text = message.content[0].text
    
    # Parse response into lines
    lines = [line.strip() for line in response_text.strip().split('\n') if line.strip()]
    
    return lines
