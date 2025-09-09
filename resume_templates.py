#resume_templates.py

from typing import Dict

def modern_template(data: Dict) -> str:
    name = data.get("name","")
    title = data.get("title","")
    location = data.get("location","")
    summary = data.get("summary","")
    skills = data.get("skills",[])
    education = data.get("education","")
    experiences = data.get("experiences",[])

    css = """
    <style>
    :root{ --bg:#ffffff; --card:#fbfdff; --accent:#1f6feb; --muted:#6b7280; --text:#111;}
    @media (prefers-color-scheme: dark) {
      :root{ --bg:#0f1724; --card:#111827; --accent:#60a5fa; --muted:#9ca3af; --text:#f8fafc;}
    }
    body { background: var(--bg); font-family: 'Segoe UI', Tahoma, Arial, sans-serif; color:var(--text); margin:0; padding:0;}
    .wrap { max-width:800px; margin:18px auto; padding:28px; background:var(--card); border-radius:12px; box-shadow:0 10px 30px rgba(15,23,42,0.06); }
    .header{ display:flex; justify-content:space-between; align-items:flex-start; gap:12px; }
    .left { flex:1 }
    .name { font-size:28px; margin:0; color:var(--accent); font-weight:700; }
    .role { margin-top:6px; color:var(--muted); }
    .meta { color:var(--muted); margin-top:6px; font-size:13px; }

    .section{ margin-top:18px; padding-top:6px; border-top:1px dashed rgba(0,0,0,0.04); }
    .section h3 { margin:0 0 8px 0; font-size:16px; color:var(--text); }
    .skills { display:flex; flex-wrap:wrap; gap:8px; margin-top:8px; }
    .chip { background:rgba(31,111,235,0.08); color:var(--accent); padding:6px 10px; border-radius:999px; font-size:13px; border:1px solid rgba(31,111,235,0.09); }

    .exp-item { margin-top:10px; }
    .exp-role { font-weight:600; font-size:14px; }
    .exp-company { color:var(--muted); font-size:13px; margin-left:8px; }
    .exp-period { color:var(--muted); font-size:12px; margin-top:4px; }
    ul { margin-top:8px; padding-left:18px; line-height:1.45; }
    </style>
    """

    skill_html = "".join([f'<span class="chip">{s}</span>' for s in skills]) if skills else "<span style='color:var(--muted)'>Not specified</span>"

    html = f"""
    {css}
    <div class="wrap">
      <div class="header">
        <div class="left">
          <h1 class="name">{name}</h1>
          <div class="role">{title}</div>
          <div class="meta">{location}</div>
        </div>
      </div>

      <div class="section">
        <h3>Profile</h3>
        <div>{summary or ''}</div>
      </div>

      <div class="section">
        <h3>Skills</h3>
        <div class="skills">{skill_html}</div>
      </div>

      <div class="section">
        <h3>Experience</h3>
    """
    if not experiences:
        html += "<div style='color:var(--muted); margin-top:8px'>No experience added.</div>"
    else:
        for exp in experiences:
            role = exp.get("role","")
            company = exp.get("company","")
            period = exp.get("start_end","")
            desc = exp.get("description","")
            html += f"""
            <div class="exp-item">
              <div><span class="exp-role">{role}</span><span class="exp-company"> — {company}</span></div>
              <div class="exp-period">{period}</div>
              <ul>
            """
            if desc:
                lines = [ln.strip() for ln in desc.splitlines() if ln.strip()]
                for ln in lines:
                    html += f"<li>{ln}</li>"
            else:
                html += f"<li>Worked as {role} at {company}.</li>"
            html += "</ul></div>"
    html += "</div>"

    html += f"""
      <div class="section">
        <h3>Education</h3>
        <div>{education or ''}</div>
      </div>

    </div>
    """
    return html

def classic_template(data: Dict) -> str:
    name = data.get("name","")
    title = data.get("title","")
    location = data.get("location","")
    summary = data.get("summary","")
    skills = data.get("skills",[])
    education = data.get("education","")
    experiences = data.get("experiences",[])

    css = """
    <style>
    body{background:#fff; font-family:Georgia, 'Times New Roman', serif; color:#111; margin:0; padding:0;}
    .wrap{max-width:800px; margin:18px auto; padding:24px;}
    .header{border-bottom:2px solid #eee; padding-bottom:10px; margin-bottom:12px;}
    .name{font-size:26px; margin:0}
    .title{color:#666; margin-top:6px}
    .two{display:flex; gap:18px}
    .leftcol{flex:2}
    .rightcol{flex:1}
    .section{margin-top:12px}
    .skills{font-size:14px; color:#333}
    ul{padding-left:18px}
    </style>
    """

    skill_text = ", ".join(skills) if skills else "Not specified"

    html = f"""
    {css}
    <div class="wrap">
      <div class="header"><h1 class="name">{name}</h1><div class="title">{title} • {location}</div></div>
      <div class="two">
        <div class="leftcol">
          <div class="section"><h3>Experience</h3>
    """
    if not experiences:
        html += "<div style='color:#666'>No experience added.</div>"
    else:
        for exp in experiences:
            role = exp.get("role","")
            company = exp.get("company","")
            period = exp.get("start_end","")
            desc = exp.get("description","")
            html += f"<div style='margin-top:10px'><strong>{role}</strong> — {company}<div style='color:#777;font-size:13px'>{period}</div><ul>"
            if desc:
                lines = [ln.strip() for ln in desc.splitlines() if ln.strip()]
                for ln in lines:
                    html += f"<li>{ln}</li>"
            else:
                html += f"<li>Worked as {role} at {company}.</li>"
            html += "</ul></div>"
    html += "</div></div>"

    html += f"""
        <div class="rightcol">
          <div class="section"><h3>Profile</h3><div>{summary or ''}</div></div>
          <div class="section"><h3>Skills</h3><div class="skills">{skill_text}</div></div>
          <div class="section"><h3>Education</h3><div>{education or ''}</div></div>
        </div>
      </div>
    </div>
    """
    return html

def elegant_template(data: Dict) -> str:
    name = data.get("name","")
    title = data.get("title","")
    location = data.get("location","")
    summary = data.get("summary","")
    skills = data.get("skills",[])
    education = data.get("education","")
    experiences = data.get("experiences",[])

    css = """
    <style>
    :root{ --bg:#ffffff; --muted:#6b7280; --accent:#0f766e; }
    @media (prefers-color-scheme: dark) { :root{ --bg:#0b1220; --muted:#9ca3af; --accent:#66d6c1; } }
    body{background:var(--bg); font-family: 'Lora', serif; color:#111; margin:0; padding:0;}
    .wrap{max-width:780px;margin:18px auto;padding:28px;border-left:6px solid var(--accent); background:#fff;}
    .name{font-size:26px;margin:0;color:var(--accent);font-weight:700}
    .role{color:var(--muted);margin-top:6px}
    .section{margin-top:18px}
    ul{padding-left:18px}
    .chips{color:var(--accent); font-style:italic}
    </style>
    """

    skill_line = ", ".join(skills) if skills else ""

    html = f"""
    {css}
    <div class="wrap">
      <h1 class="name">{name}</h1>
      <div class="role">{title} • {location}</div>
      <div class="section"><h3>Profile</h3><div>{summary or ''}</div></div>
      <div class="section"><h3>Skills</h3><div class="chips">{skill_line}</div></div>
      <div class="section"><h3>Experience</h3>
    """
    if not experiences:
        html += "<div style='color:var(--muted)'>No experience added.</div>"
    else:
        for exp in experiences:
            role = exp.get("role","")
            company = exp.get("company","")
            period = exp.get("start_end","")
            desc = exp.get("description","")
            html += f"<div style='margin-top:10px'><strong>{role}</strong> — {company}<div style='color:var(--muted);font-size:13px'>{period}</div><ul>"
            if desc:
                lines = [ln.strip() for ln in desc.splitlines() if ln.strip()]
                for ln in lines:
                    html += f"<li>{ln}</li>"
            else:
                html += f"<li>Worked as {role} at {company}.</li>"
            html += "</ul></div>"
    html += "</div>"

    html += f"<div class='section'><h3>Education</h3><div>{education or ''}</div></div></div>"
    return html

def minimal_template(data: Dict) -> str:
    name = data.get("name","")
    title = data.get("title","")
    summary = data.get("summary","")
    skills = data.get("skills",[])
    education = data.get("education","")
    experiences = data.get("experiences",[])

    skill_line = ", ".join(skills) if skills else ""

    html = f"""
    <div style="font-family:Arial,Helvetica,sans-serif; max-width:760px; margin:18px auto; padding:20px; color:#111;">
      <h1 style="margin:0;font-size:24px">{name}</h1>
      <div style="color:#666;margin-bottom:12px">{title}</div>
      <div style="margin-bottom:12px"><strong>Profile</strong><div>{summary or ''}</div></div>
      <div style="margin-bottom:12px"><strong>Skills</strong><div>{skill_line}</div></div>
      <div style="margin-bottom:12px"><strong>Experience</strong>
    """
    if not experiences:
        html += "<div style='color:#666'>No experience added.</div>"
    else:
        for exp in experiences:
            role = exp.get("role","")
            company = exp.get("company","")
            period = exp.get("start_end","")
            desc = exp.get("description","")
            html += f"<div style='margin-top:8px'><strong>{role}</strong> — {company}<div style='color:#666;font-size:13px'>{period}</div><ul>"
            if desc:
                lines = [ln.strip() for ln in desc.splitlines() if ln.strip()]
                for ln in lines:
                    html += f"<li>{ln}</li>"
            else:
                html += f"<li>Worked as {role} at {company}.</li>"
            html += "</ul></div>"
    html += "</div>"

    html += f"<div style='margin-top:12px'><strong>Education</strong><div>{education or ''}</div></div></div>"
    return html

def get_template_html(data: Dict, template_name: str) -> str:
    t = (template_name or "").strip().lower()
    if t == "modern":
        return modern_template(data)
    if t == "classic":
        return classic_template(data)
    if t == "elegant":
        return elegant_template(data)
    return minimal_template(data)

def build_prompt_for_groq(data: Dict, template_name: str) -> str:
    parts = [
        f"Template: {template_name}",
        f"Name: {data.get('name','')}",
        f"Title: {data.get('title','')}",
        f"Location: {data.get('location','')}",
        f"Summary: {data.get('summary','')}",
        f"Skills: {', '.join(data.get('skills', []))}",
        f"Education: {data.get('education','')}",
        "Experiences:"
    ]
    for e in data.get("experiences", []):
        parts.append(f"- {e.get('role','')} at {e.get('company','')} ({e.get('start_end','')}). {e.get('description','')}")
    prompt = (
        "You are a helpful assistant that outputs only HTML for a resume. Using the user information below, produce an ATS-friendly resume formatted according to the requested template. "
        "Return ONLY valid HTML (no markdown, no code fences, no extra explanation). Use short achievement-oriented bullets.\n\n"
        + "\n".join(parts)
    )
    return prompt
