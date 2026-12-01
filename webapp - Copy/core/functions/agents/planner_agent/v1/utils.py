import json
import re
from core.functions.logging.logger import log_error


def normalize_files(files):

    if not isinstance(files, (list, tuple, set)):
        return []

    normalized_files = []
    seen = set()

    def normalize_path(p):
        if not isinstance(p, str):
            return ""

        p = p.strip().replace("\\", "/")
        p = re.sub(r"/+", "/", p)

        if p.startswith("./"):
            p = p[2:]

        if p.endswith("/") and len(p) > 1:
            p = p[:-1]

        return p

    for f in files:
        if isinstance(f, dict):
            path = f.get("path") or f.get("name")
        else:
            path = f

        if not path:
            continue

        if not isinstance(path, str):
            path = str(path)

        path = normalize_path(path)

        if not path:
            continue

        key = path.lower()

        if key not in seen:
            seen.add(key)
            normalized_files.append({"path": path})

    return normalized_files


def fix_inner_quotes(json_str):

    if not isinstance(json_str, str):
        return ""

    if not json_str.strip():
        return json_str

    parts = re.split(r'((?<!\\)"content"\s*:\s*)', json_str)

    # 🔥 filter out splits that occur inside strings
    filtered_parts = [parts[0]]

    i = 1
    while i < len(parts):
        key_part = parts[i]
        value_part = parts[i + 1] if i + 1 < len(parts) else ""

        prefix = "".join(filtered_parts) + key_part

        # count real quotes
        quote_count = 0
        j = 0
        while j < len(prefix):
            if prefix[j] == '"':
                backslash_count = 0
                k = j - 1
                while k >= 0 and prefix[k] == '\\':
                    backslash_count += 1
                    k -= 1

                if backslash_count % 2 == 0:
                    quote_count += 1
            j += 1

        if quote_count % 2 != 0:
            # inside string → merge back
            filtered_parts[-1] += key_part + value_part
        else:
            filtered_parts.append(key_part)
            filtered_parts.append(value_part)

        i += 2

    parts = filtered_parts

    if len(parts) == 1:
        return json_str

    fixed = parts[0]

    i = 1
    while i < len(parts):
        key_part = parts[i]  # '"content":'
        value_part = parts[i + 1] if i + 1 < len(parts) else ""

        part = value_part
        if not part.strip():
            log_error("Malformed content field (missing colon) → skipping fix")
            fixed += key_part + ' ""' + part
            i += 2
            continue
        
        start_idx = -1
        idx = 0
        while idx < len(part):
            if part[idx] == '"':
                backslash_count = 0
                k = idx - 1
                while k >= 0 and part[k] == '\\':
                    backslash_count += 1
                    k -= 1

                if backslash_count % 2 == 0:
                    start_idx = idx
                    break
            idx += 1
        if start_idx == -1:
            log_error("Malformed content field detected → skipping fix")
            fixed += key_part + ' ""' + part
            i += 2
            continue

        j = start_idx + 1
        content_chars = []
        while j < len(part):
            char = part[j]

            if char == '"':
                backslash_count = 0
                k = j - 1
                while k >= 0 and part[k] == '\\':
                    backslash_count += 1
                    k -= 1

                if backslash_count % 2 == 0:
                    break

            content_chars.append(char)
            j += 1

        if j >= len(part):
            log_error("Unclosed content string detected → skipping fix")
            fixed += key_part + ' ""'
            i += 2
            continue

        content = "".join(content_chars).strip()

        # escape unescaped quotes
        fixed_content = []
        i2 = 0
        while i2 < len(content):
            if content[i2] == '"':
                backslash_count = 0
                k = i2 - 1
                while k >= 0 and content[k] == '\\':
                    backslash_count += 1
                    k -= 1

                if backslash_count % 2 == 0:
                    fixed_content.append('\\"')
                else:
                    fixed_content.append('"')
            else:
                fixed_content.append(content[i2])
            i2 += 1

        content = "".join(fixed_content)

        remaining = part[j + 1:]

        fixed += f'{key_part}"{content}"' + remaining

        i += 2
        
    try:
        json.loads(fixed)
    except Exception:
        log_error("fix_inner_quotes produced invalid JSON → returning original")
        return json_str

    return fixed