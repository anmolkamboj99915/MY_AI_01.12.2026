import re
import json

from core.functions.logging.logger import log_error


def extract_and_clean_json(response, request_id=None, job_id=None):

    if not response:
        log_error("Empty planner response", request_id=request_id, job_id=job_id)
        raise ValueError("Planner returned empty response")

    if not isinstance(response, str):
        response = str(response)

    # ================= REMOVE MARKDOWN FIRST =================
    response = re.sub(r"```json|```", "", response).strip()

    # ================= EXTRACT JSON =================
    matches = []

    stack = []
    start_idx = None
    in_string = False
    escape = False

    for i, ch in enumerate(response):
        if not in_string:
            if ch == '"':
                in_string = True
            # normal processing continues below
        else:
            if ch == '"':
                # count preceding backslashes
                backslash_count = 0
                j = i - 1
                while j >= 0 and response[j] == '\\':
                    backslash_count += 1
                    j -= 1

                # if even → quote is NOT escaped → close string
                if backslash_count % 2 == 0:
                    in_string = False
            continue

        if ch in "{[":
            if not stack:
                start_idx = i
            stack.append(ch)
        elif ch in "}]":
            if stack:
                last = stack[-1]

                if (last == "{" and ch == "}") or (last == "[" and ch == "]"):
                    stack.pop()

                    if not stack and start_idx is not None:
                        candidate = response[start_idx:i+1]
                        if len(candidate.strip()) > 2:
                            matches.append(candidate)
                else:
                    # ❗ invalid structure → reset
                    stack = []
                    start_idx = None
                    continue

    # 🔥 largest first
    matches = sorted(matches, key=len, reverse=True)

    if not matches:
        log_error(f"No valid JSON found → {response[:500]}", request_id=request_id, job_id=job_id)
        raise ValueError("Planner returned no valid JSON")

    raw_json = None

    for candidate in matches:
        try:
            if isinstance(candidate, str):
                json.loads(candidate)
            elif isinstance(candidate, dict):
                pass
            else:
                raise ValueError("Invalid response type")
            raw_json = candidate
            break
        except Exception:
            continue

    if not raw_json:
        raw_json = matches[0]

    # ================= REMOVE CONTENT FIELDS =================
    placeholder_map = {}

    def replace_content(match):
        key = f"__CONTENT_{len(placeholder_map)}__"
        full_match = match.group(0)
        colon_idx = full_match.find(":")
        value = full_match[colon_idx + 1:].strip() if colon_idx != -1 else '""'
        
        if value.startswith('"') and value.endswith('"'):
            try:
                if isinstance(value, dict):
                    value = json.dumps(value)
                elif isinstance(value, str):
                    value = json.dumps(json.loads(value))
                else:
                    raise ValueError("Invalid response type")
            except Exception:
                pass
            
        placeholder_map[key] = value
        return f'"content": "{key}"'
    


    def replace_content_fields(json_str):
        result = []
        i = 0
        n = len(json_str)

        while i < n:
            if json_str[i:i+9] == '"content"':

                # 🔥 check if inside string
                quote_count = 0
                q = 0
                while q < i:
                    if json_str[q] == '"':
                        backslash_count = 0
                        k = q - 1
                        while k >= 0 and json_str[k] == '\\':
                            backslash_count += 1
                            k -= 1

                        if backslash_count % 2 == 0:
                            quote_count += 1
                    q += 1

                if quote_count % 2 != 0:
                    # inside string → skip
                    result.append(json_str[i])
                    i += 1
                    continue

                k = i - 1
                while k >= 0 and json_str[k].isspace():
                    k -= 1

                if k >= 0 and json_str[k] not in '{,':
                    result.append(json_str[i])
                    i += 1
                    continue
                # find colon
                j = i + 9
                while j < n and json_str[j] != ':':
                    j += 1
                j += 1  # skip colon

                # skip whitespace
                while j < n and json_str[j].isspace():
                    j += 1

                # determine value type
                start = j

                if j < n and json_str[j] == '"':
                    # string value
                    j += 1
                    while j < n:
                        if json_str[j] == '"':
                            backslash_count = 0
                            k = j - 1
                            while k >= 0 and json_str[k] == '\\':
                                backslash_count += 1
                                k -= 1

                            if backslash_count % 2 == 0:
                                j += 1
                                break
                        j += 1

                elif j < n and json_str[j] == '{':
                    # structured value → use stack
                    stack = [json_str[j]]
                    j += 1
                    in_str = False

                    while j < n and stack:
                        ch = json_str[j]

                        if not in_str:
                            if ch == '"':
                                in_str = True
                            elif ch == '{':
                                stack.append('{')
                            elif ch == '}':
                                if stack and stack[-1] == '{':
                                    stack.pop()
                                else:
                                    # ❗ invalid structure → break safely
                                    break
                        else:
                            if ch == '"':
                                backslash_count = 0
                                k = j - 1
                                while k >= 0 and json_str[k] == '\\':
                                    backslash_count += 1
                                    k -= 1

                                if backslash_count % 2 == 0:
                                    in_str = False

                        j += 1
                else:
                    # fallback (primitive)
                    if j < n and json_str[j] == '[':
                        stack = ['[']
                        j += 1
                        in_str = False

                        while j < n and stack:
                            ch = json_str[j]

                            if not in_str:
                                if ch == '"':
                                    in_str = True
                                elif ch == '[':
                                    stack.append('[')
                                elif ch == ']':
                                    if stack and stack[-1] == '[':
                                        stack.pop()
                                    else:
                                        # ❗ invalid structure → break safely
                                        break
                            else:
                                if ch == '"':
                                    backslash_count = 0
                                    k = j - 1
                                    while k >= 0 and json_str[k] == '\\':
                                        backslash_count += 1
                                        k -= 1

                                    if backslash_count % 2 == 0:
                                        in_str = False

                            j += 1
                    else:
                        while j < n and json_str[j] not in ',}':
                            j += 1

                full_match = json_str[i:j]

                key = f"__CONTENT_{len(placeholder_map)}__"
                parts = full_match.split(":", 1)
                value = parts[1].strip() if len(parts) > 1 else '""'

                placeholder_map[key] = value
                result.append(f'"content": "{key}"')

                i = j
            else:
                result.append(json_str[i])
                i += 1

        return "".join(result)


    if isinstance(raw_json, dict):
        raw_json = json.dumps(raw_json)

    temp_json = replace_content_fields(raw_json)

    # ================= JSON AUTO-FIX =================
    temp_json = re.sub(r"}\s*{", "},{", temp_json)

    # wrap into array ONLY if multiple root objects detected
    if temp_json.count("},{") > 0 and not temp_json.strip().startswith("["):
        temp_json = f"[{temp_json}]"
        
    temp_json = re.sub(r",\s*}", "}", temp_json)
    temp_json = re.sub(r",\s*]", "]", temp_json)
    temp_json = re.sub(r"(?<!\\)'([^']*)'", r'"\1"', temp_json)
    # ================= TRY PARSE =================
    try:
        if isinstance(temp_json, dict):
            parsed = temp_json
        elif isinstance(temp_json, str):
            parsed = json.loads(temp_json)
        else:
            raise ValueError("Invalid response type")

    except Exception as e:
        log_error(
            "JSON parsing failed (structure level)",
            request_id=request_id,
            job_id=job_id,
            exc=e
        )
        raise ValueError(f"Invalid JSON structure: {str(e)}")

    # ================= RESTORE CONTENT =================
    def restore_content(obj):
        if isinstance(obj, dict):
            return {k: restore_content(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [restore_content(v) for v in obj]
        elif isinstance(obj, str) and obj.startswith("__CONTENT_") and obj in placeholder_map:
            value = placeholder_map[obj]

            try:
                if isinstance(value, dict):
                    return value
                elif isinstance(value, str):
                    try:
                        return json.loads(value)
                    except Exception:
                        return value.strip('"')
                else:
                    raise ValueError("Invalid response type")
            except Exception:
                return value.strip('"')
        return obj

    parsed = restore_content(parsed)
    json_str = json.dumps(parsed)

    # ================= FINAL VALIDATION =================
    try:
        if isinstance(json_str, dict):
            parsed = json_str
        elif isinstance(json_str, str):
            parsed = json.loads(json_str)
        else:
            raise ValueError("Invalid response type")
    except Exception as e:
        log_error(
            "Final JSON validation failed",
            request_id=request_id,
            job_id=job_id,
            exc=e
        )
        raise ValueError(f"Final JSON invalid: {str(e)}")

    if len(json_str) > 20000:
        log_error(
            "JSON too large (truncated safely)",
            request_id=request_id,
            job_id=job_id
        )
        try:
            if isinstance(json_str, dict):
                parsed = json_str
            elif isinstance(json_str, str):
                parsed = json.loads(json_str)
            else:
                raise ValueError("Invalid response type")
        except Exception:
            pass

    return parsed
