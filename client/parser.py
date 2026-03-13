import re
from pathlib import Path

DOC_TAG_PATTERN = re.compile(r'@doc[:\s]+([\w\-_]+)\s*')

def parse_file(file_path):
    file_path = Path(file_path)
    if not file_path.exists():
        return []
    
    content = file_path.read_text(encoding='utf-8', errors='replace')
    lines = content.splitlines()
    
    results = []
    
    for i, line in enumerate(lines):
        match = DOC_TAG_PATTERN.search(line)
        if match:
            doc_id = match.group(1)
            start_line = i
            end_line = i
            comment_lines = [line]
            
            j = i + 1
            while j < len(lines):
                next_line = lines[j]
                stripped = next_line.strip()
                if stripped.startswith('#') or stripped.startswith('//') or (stripped and not stripped[0].isalnum()):
                    comment_lines.append(next_line)
                    end_line = j
                    j += 1
                else:
                    break
            
            results.append({
                'doc_id': doc_id,
                'start_line': start_line,
                'end_line': end_line,
                'content': '\n'.join(comment_lines)
            })
    
    return results

def extract_clean_content(comment_content):
    lines = comment_content.splitlines()
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#'):
            cleaned_line = stripped.lstrip('#').lstrip()
        elif stripped.startswith('//'):
            cleaned_line = stripped.lstrip('/').lstrip()
        else:
            cleaned_line = line
        
        match = DOC_TAG_PATTERN.search(cleaned_line)
        if match:
            cleaned_line = cleaned_line[:match.start()] + cleaned_line[match.end():]
        
        cleaned.append(cleaned_line)
    
    return '\n'.join(cleaned).strip()

def update_comment_in_file(file_path, doc_id, new_content, start_line, end_line):
    file_path = Path(file_path)
    if not file_path.exists():
        return False
    
    content = file_path.read_text(encoding='utf-8', errors='replace')
    lines = content.splitlines(keepends=True)
    
    if start_line < 0 or end_line >= len(lines):
        return False
    
    original_comment = lines[start_line:end_line+1]
    indent = ''
    for line in original_comment:
        stripped = line.lstrip()
        if stripped:
            indent = line[:len(line) - len(stripped)]
            break
    
    new_lines = []
    first_line = True
    for line in new_content.splitlines():
        if first_line:
            new_lines.append(f'{indent}# @doc: {doc_id} {line}\n')
            first_line = False
        else:
            if line.strip():
                new_lines.append(f'{indent}# {line}\n')
            else:
                new_lines.append(f'{indent}#\n')
    
    lines[start_line:end_line+1] = new_lines
    
    file_path.write_text(''.join(lines), encoding='utf-8')
    return True
