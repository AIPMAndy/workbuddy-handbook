#!/usr/bin/env python3
"""Single-source builder: guide.md + prompts.json => GitHub Pages site + PDF."""
from __future__ import annotations
import json, re, html, shutil, subprocess, sys
from pathlib import Path
import mistune
from bs4 import BeautifulSoup
from weasyprint import HTML
ROOT=Path(__file__).resolve().parents[1]
GUIDE=(ROOT/'content/guide.md').read_text(encoding='utf-8')
PROMPTS=json.loads((ROOT/'content/prompts.json').read_text(encoding='utf-8'))
DOCS=ROOT/'docs'; ASSETS=DOCS/'assets'; DL=DOCS/'downloads'
DOCS.mkdir(exist_ok=True); ASSETS.mkdir(exist_ok=True); DL.mkdir(exist_ok=True)
SITE_URL='https://aipmandy.github.io/workbuddy-handbook/'
OG_IMAGE=SITE_URL+'assets/social-preview.png'
OG_TITLE='WorkBuddy 实战手册 · 工时试算与 30 份任务模板｜Andy'
OG_DESC='比较手动和 AI 加复核的工时，试算月度节省，再从 WorkBuddy 的 30 份模板中挑选任务。免费开放完整教程和 PDF。'
REPO_URL='https://github.com/AIPMAndy/workbuddy-handbook'
SOURCE_URL='https://github.com/AIPMAndy/workbuddy-handbook/blob/main/'
PERSONAL_URL='https://metaver.vip/'
COMPANY_URL='https://www.a6no1.cn/'
WORKBUDDY_URL='https://www.workbuddy.cn/'
md=mistune.create_markdown(plugins=['table','task_lists','url','strikethrough'])
body=BeautifulSoup(md(GUIDE),'html.parser')
heads=[]
for n,h in enumerate(body.find_all(['h1','h2','h3'])):
    name=h.get_text(' ',strip=True)
    slug=('h'+str(n))
    h['id']=slug
    if h.name=='h2': heads.append((slug,name))
# Convert duplicated guide title to styled subtitle; only hero remains an H1 (SEO).
first_title=body.find('h1')
if first_title: first_title.name='div'; first_title['class']=['guide-source-title']
# Main site elements, prompts rendered from JSON.
nav=''.join(f'<a href="#{id}">{html.escape(name)}</a>' for id,name in heads)
section_count=len(heads)
prompt_cards=[]
for p in PROMPTS:
    riskclass='high' if p['risk']=='高' else 'medium' if p['risk']=='中' else 'low'
    prompt_cards.append(f'''<article class="prompt-card" data-category="{html.escape(p['category'])}" data-query="{html.escape((p['title']+' '+p['goal']+' '+p['category']).lower(),quote=True)}">
      <div class="prompt-meta"><span class="prompt-id">{p['id']}</span><span class="prompt-cat">{html.escape(p['category'])}</span><span class="risk {riskclass}">风险 {p['risk']}</span></div>
      <h3>{html.escape(p['title'])}</h3><p>{html.escape(p['goal'])}</p>
      <div class="prompt-files"><span>产物</span>{html.escape(p['output'])}</div>
      <details><summary>查看完整八字段指令</summary><pre class="prompt-text">{html.escape(p['prompt'])}</pre><p class="prompt-note">{html.escape(p['status'])}</p></details>
      <button class="copy-prompt" type="button" data-copy="{p['id']}">复制指令</button>
    </article>''')
categories=sorted(set(p['category'] for p in PROMPTS))
opts=''.join(f'<option value="{html.escape(c)}">{html.escape(c)}</option>' for c in categories)
content_html=str(body)
web_body=BeautifulSoup(content_html, 'html.parser')
for checkbox in web_body.select('.task-list-item-checkbox'):
    checkbox['aria-label']=checkbox.parent.get_text(' ',strip=True)
web_content=str(web_body)
prompt_data=json.dumps({p['id']:p['prompt'] for p in PROMPTS},ensure_ascii=False).replace('</','<\\/')
print_meta=f'版本 v1.1 · 资料核验于 2026-11-14 · {section_count} 个主要章节 · {len(PROMPTS)} 个模板'
site=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#f7fbf6"><title>WorkBuddy 实战手册 · 工时试算与 30 份任务模板｜Andy</title>
<meta name="description" content="比较手动和 AI 加复核的工时，试算月度节省，再从 WorkBuddy 的 30 份模板中挑选任务。免费开放完整教程和 PDF。">
<meta name="robots" content="index,follow"><link rel="canonical" href="{SITE_URL}"><link rel="alternate" href="./llms.txt" type="text/plain" title="WorkBuddy 手册导读 / AI guide"><meta property="og:type" content="website"><meta property="og:title" content="{OG_TITLE}"><meta property="og:description" content="{OG_DESC}"><meta property="og:url" content="{SITE_URL}"><meta property="og:image" content="{OG_IMAGE}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="WorkBuddy 实战手册 · 工时试算与 30 份任务模板｜Andy"><meta name="twitter:description" content="比较手动和 AI 加复核的工时，试算月度节省，再从 WorkBuddy 的 30 份模板中挑选任务。免费开放完整教程和 PDF。"><meta name="twitter:image" content="{OG_IMAGE}">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css">
<script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@type':'TechArticle','headline':'WorkBuddy 从零到精通：普通人用 AI Agent 完成真实工作的实战手册','dateModified':'2026-11-14','datePublished':'2026-11-14','inLanguage':'zh-CN','author':{'@type':'Person','name':'AI酋长Andy','url':'https://metaver.vip/'},'publisher':{'@type':'Organization','name':'星觉科技','url':'https://www.a6no1.cn/'},'isAccessibleForFree':True,'mainEntityOfPage':SITE_URL,'image':OG_IMAGE},ensure_ascii=False)}</script><meta property="og:image:alt" content="WorkBuddy 实战手册 · 工时试算与 30 份任务模板｜Andy">
<meta property="og:locale" content="zh_CN">
<meta property="og:locale:alternate" content="en_US">
<script src="assets/app.js" defer blocking="render"></script><style>
html:has(#worked-example:target){{scroll-behavior:auto}}
#worked-example{{background:var(--sheet);color:var(--type);font-family:var(--bodyface);scroll-margin-top:1rem;overflow-wrap:anywhere}}
#worked-example .book-in{{padding-block:clamp(22px,3vw,38px);border-top:1px solid var(--hair);border-bottom:1px solid var(--hair)}}
#worked-example h2{{color:inherit;margin:0 0 .5em;font:600 clamp(19px,2vw,25px)/1.4 var(--bookface);letter-spacing:-.01em}}
#worked-example p{{margin:.45em 0 0;max-width:76ch;font:400 16px/1.7 var(--bodyface);color:inherit}}
#worked-example .example-note{{font-size:14px;color:var(--book-muted)}}
#worked-example details{{background:transparent;color:inherit;border:0;margin:6px 0 0;padding:0;box-shadow:none}}
#worked-example summary,#worked-example a{{font:600 14px/1.45 var(--bodyface);color:var(--inkmark);cursor:pointer}}
#worked-example summary{{display:list-item;min-height:44px;padding:12px 0;list-style:revert}}
#worked-example summary::after{{content:none}}
#worked-example .example-refs{{display:flex;gap:0 24px;flex-wrap:wrap;margin-top:8px}}
#worked-example a{{display:inline-flex;align-items:center;min-height:44px;text-decoration:underline;text-underline-offset:4px}}
#worked-example :focus-visible{{outline:2px solid currentColor;outline-offset:3px}}
</style>
<style>
#calc-form .calc-result{{grid-template-columns:repeat(2,minmax(0,1fr))}}
#calc-form strong{{overflow-wrap:anywhere}}
#calc-feedback{{font-size:14px;color:#8c2b22;line-height:1.55}}
#calc-feedback:empty{{display:none}}
#calc-form [aria-invalid=true]{{border-color:#8c2b22}}
@media(max-width:420px){{#calc-form .calc-result{{grid-template-columns:1fr}}}}
</style>
</head><body>
<a class="book-skip" href="#main"><span class="cn-text" lang="zh-CN">跳到正文</span><span class="en-text" lang="en">Skip to content</span></a>
<header class="book-bar">
  <div class="book-in">
    <a class="book-brand" href="#top"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M2 5l5 14 5-11 5 11 5-14M12 17v2"/></svg>WorkBuddy</a>
    <nav class="book-links" data-zh-label="主导航" data-en-label="Main navigation" aria-label="主导航"><a href="#guide"><span class="cn-text" lang="zh-CN">完整手册</span><span class="en-text" lang="en">Guide (ZH)</span></a><a href="#quickstart"><span class="cn-text" lang="zh-CN">首次使用</span><span class="en-text" lang="en">Start (ZH)</span></a><a href="#prompts"><span class="cn-text" lang="zh-CN">任务模板</span><span class="en-text" lang="en">Templates (ZH)</span></a><a href="#calculator"><span class="cn-text" lang="zh-CN">成本核算</span><span class="en-text" lang="en">Costs (ZH)</span></a><a href="#contact"><span class="cn-text" lang="zh-CN">作者</span><span class="en-text" lang="en">Andy</span></a><a class="en-text" lang="en" href="#field-index">Work templates</a>
      <a class="en-text" lang="en" href="#exercises">Exercises</a>
      <a class="en-text" lang="en" href="#edition">Chinese edition</a>
      <a class="en-text" lang="en" href="#andy-links">Contact</a></nav>
    <div class="book-utilities">

      <button class="book-lang" type="button" data-title="WorkBuddy guide · Compare time and review costs" data-description="Estimate monthly time savings with review included. Pick a task, write a clear brief and check the resulting files." lang="en" aria-label="EN · Switch to English"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg><span class="cn-text" lang="zh-CN">EN</span><span class="en-text" lang="en">中文</span></button>
      <button class="book-menu" id="book-menu" type="button" aria-label="打开菜单" aria-expanded="false" aria-controls="book-nav"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M3 7h18M3 12h18M3 17h18"/></svg></button>
    </div>
  </div>
  <nav class="book-more" id="book-nav" data-zh-label="手机导航" data-en-label="Mobile navigation" aria-label="手机导航" hidden><a href="#guide"><span class="cn-text" lang="zh-CN">完整手册</span><span class="en-text" lang="en">Guide (ZH)</span></a><a href="#quickstart"><span class="cn-text" lang="zh-CN">首次使用</span><span class="en-text" lang="en">Start (ZH)</span></a><a href="#prompts"><span class="cn-text" lang="zh-CN">任务模板</span><span class="en-text" lang="en">Templates (ZH)</span></a><a href="#calculator"><span class="cn-text" lang="zh-CN">成本核算</span><span class="en-text" lang="en">Costs (ZH)</span></a><a href="#contact"><span class="cn-text" lang="zh-CN">作者</span><span class="en-text" lang="en">Andy</span></a><a class="en-text" lang="en" href="#field-index">Work templates</a>
      <a class="en-text" lang="en" href="#exercises">Exercises</a>
      <a class="en-text" lang="en" href="#edition">Chinese edition</a>
      <a class="en-text" lang="en" href="#andy-links">Contact</a>
    <a href="downloads/workbuddy-handbook.pdf" download><span class="cn-text" lang="zh-CN">下载中文 PDF</span><span class="en-text" lang="en">Download PDF (Chinese)</span></a>
    <a href="https://github.com/AIPMAndy/workbuddy-handbook" target="_blank" rel="noopener noreferrer">GitHub</a>
  </nav>
</header>
<div class="book-pop" role="status" aria-live="polite"></div>
<dialog class="manual-copy" aria-labelledby="copy-title">
  <form method="dialog"><p id="copy-title"><span class="cn-text" lang="zh-CN">浏览器无法自动复制。已选中文字，长按或按 ⌘/Ctrl + C 复制。</span><span class="en-text" lang="en">Automatic copy is unavailable. Press and hold, or use ⌘/Ctrl + C to copy the selection.</span></p>
  <textarea readonly data-zh-label="手动复制内容" data-en-label="Text to copy" aria-label="手动复制内容"></textarea><button class="action"><span class="cn-text" lang="zh-CN">完成</span><span class="en-text" lang="en">Done</span></button></form>
</dialog>
<main id="main">
  <section class="desk" id="top" aria-labelledby="hero-title">
    <div class="book-in">
  <div class="time-title">
    <div>
      <p class="folio">WORKBUDDY　 /　 <span class="cn-text" lang="zh-CN">独立实战手册</span><span class="en-text" lang="en">INDEPENDENT GUIDE</span></p>
      <h1 id="hero-title"><span class="cn-text" lang="zh-CN">这件事值得<br>交给 <em>WorkBuddy</em> 吗？</span><span class="en-text" lang="en">Is it worth using<br><em>WorkBuddy?</em></span></h1>
      <p class="dek"><span class="cn-text" lang="zh-CN">把准备、等待和人工复核都算进去，再决定哪些工作值得重复做。</span><span class="en-text" lang="en">Include setup, waiting and review time. Compare a manual run with an assisted one before you automate.</span></p>
    </div>
    <div class="run">
      <a class="action" href="#prompts"><span class="cn-text" lang="zh-CN">挑选任务模板</span><span class="en-text" lang="en">Templates (ZH)</span><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a><a class="ghost" href="downloads/workbuddy-handbook.pdf" download><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 16v4h16v-4M12 3v12m-5-5 5 5 5-5"/></svg><span class="cn-text" lang="zh-CN">下载 PDF</span><span class="en-text" lang="en">PDF (ZH)</span></a>
    </div>
  </div>
  <div class="timesheet">
    <div class="time-setup"><div class="time-field">
      <label for="adjust-frequency"><span class="cn-text" lang="zh-CN">每月次数</span><span class="en-text" lang="en">Runs per month</span><output for="adjust-frequency" id="value-frequency">12</output></label>
      <input id="adjust-frequency" type="range" min="0" max="80" value="12" step="1">
    </div><div class="time-field">
      <label for="adjust-manual"><span class="cn-text" lang="zh-CN">手动耗时（分钟）</span><span class="en-text" lang="en">Manual minutes</span><output for="adjust-manual" id="value-manual">45</output></label>
      <input id="adjust-manual" type="range" min="0" max="120" value="45" step="1">
    </div><div class="time-field">
      <label for="adjust-agent"><span class="cn-text" lang="zh-CN">AI 加复核（分钟）</span><span class="en-text" lang="en">AI + review minutes</span><output for="adjust-agent" id="value-agent">18</output></label>
      <input id="adjust-agent" type="range" min="0" max="120" value="18" step="1">
    </div></div>
    <div class="time-result">
      <div class="time-number" aria-live="polite">
        <span id="time-metric"></span>
        <div><strong id="time-balance">5.4</strong> <span class="cn-text" lang="zh-CN">小时</span><span class="en-text" lang="en">hours</span></div>
      </div>
      <div class="time-plot"><div class="time-bars" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><span id="time-percent"></span></div>
      <a href="#calculator"><span class="cn-text" lang="zh-CN">加入费用细算</span><span class="en-text" lang="en">Add costs (ZH)</span><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a>
    </div>
  </div>
  <div class="time-note">
    <p><span class="cn-text" lang="zh-CN">数值仅供试算，修改后同步到下方计算器。分享时不包含你的输入。</span><span class="en-text" lang="en">These are estimates. Changes sync with the calculator below. Shared links exclude your numbers.</span></p>
    <a href="https://www.workbuddy.cn/" target="_blank" rel="noopener noreferrer"><span class="cn-text" lang="zh-CN">WorkBuddy 官网</span><span class="en-text" lang="en">WorkBuddy website</span> ↗</a>
  </div>
</div>
  </section>
  <section id="take-home" aria-labelledby="take-name" hidden>
    <div class="book-in">
      <p id="take-shared" hidden></p>
      <div class="take-layout">
        <div class="take-intro">
          <div class="take-edition"><span id="take-type"></span><span aria-hidden="true"> / </span>ANDY</div>
          <h2 id="take-name" tabindex="-1"></h2>
          <p id="take-example"></p>
          <button id="take-back" type="button" data-word="back"></button>
        </div>
        <div class="take-work">
          <div class="take-row"><h3 data-word="check"></h3><span role="status" id="take-progress"></span></div>
          <div class="take-checks">
            <label><input type="checkbox"><span></span></label>
            <label><input type="checkbox"><span></span></label>
            <label><input type="checkbox"><span></span></label>
          </div>
          <div class="take-actions">
            <button type="button" id="take-copy" class="take-main" data-word="copy"></button>
            <button type="button" id="take-save" data-word="save"></button>
            <button type="button" id="take-share" aria-describedby="take-safe" data-word="share"></button>
          </div>
          <p id="take-safe" data-word="safe"></p>
        </div>
      </div>
      <details id="take-ask">
        <summary><span data-word="prepare"></span><span id="take-scope"></span></summary>
        <div class="take-layout">
          <div class="take-info">
            <h3 data-word="fit"></h3>
            <p data-word="offer"></p>
            <p data-word="privacy"></p>
          </div>
          <form id="take-form" method="dialog" novalidate autocomplete="off">
            <label for="take-goal" data-word="goal"></label>
            <textarea id="take-goal" rows="2" required minlength="6" maxlength="160" aria-describedby="take-error"></textarea>
            <label for="take-issue" data-word="issue"></label>
            <textarea id="take-issue" rows="2" required minlength="6" maxlength="160" aria-describedby="take-error"></textarea>
            <p id="take-error" role="alert"></p>
            <button type="submit" class="take-main" data-word="make"></button>
            <div id="take-out" hidden>
              <p id="take-note" tabindex="-1"></p>
              <p data-word="next"></p>
              <div class="take-actions">
                <button type="button" id="take-copy-note" data-word="copyNote"></button>
                <a id="take-consult" href="https://metaver.vip/services#consult" target="_blank" rel="noopener noreferrer" data-word="go"></a>
              </div>
            </div>
          </form>
        </div>
      </details>
    </div>
  </section>
  <div class="colophon" id="andy-links">
    <div class="book-in">
      <span class="byline"><b>Andy</b> <span class="cn-text" lang="zh-CN">独立编写</span><span class="en-text" lang="en">Independent guide</span></span>
      <button class="book-wechat" type="button" data-copy-wechat><span class="cn-text" lang="zh-CN">微信 AIPMAndy</span><span class="en-text" lang="en">WeChat AIPMAndy</span> <svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> <span class="cn-text" lang="zh-CN">复制</span><span class="en-text" lang="en">Copy</span></button>
      <a href="https://x.com/AIPMAndy" target="_blank" rel="noopener noreferrer">X @AIPMAndy ↗</a>
      <a href="https://metaver.vip/" target="_blank" rel="noopener noreferrer"><span class="cn-text" lang="zh-CN">个人官网</span><span class="en-text" lang="en">Andy’s site</span> ↗</a>
      <a href="https://www.a6no1.cn/" target="_blank" rel="noopener noreferrer"><span class="cn-text" lang="zh-CN">公司官网</span><span class="en-text" lang="en">Company</span> ↗</a>
      <a href="https://github.com/AIPMAndy/workbuddy-handbook" target="_blank" rel="noopener noreferrer">GitHub ↗</a>
      <button type="button" class="book-share"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M9 15l6-6M7 10l-3 3a5 5 0 0 0 7 7l3-3m-4-10 3-3a5 5 0 0 1 7 7l-3 3"/></svg><span class="cn-text" lang="zh-CN">分享链接</span><span class="en-text" lang="en">Share</span></button>
    </div>
  </div>
  <section id="worked-example" tabindex="-1">
    <div class="book-in">
      <div class="cn-text" lang="zh-CN" itemscope itemtype="https://schema.org/Question">
        <h2 itemprop="name">每月做 12 份报告，扣掉工具费能省多少？</h2>
        <div itemprop="suggestedAnswer" itemscope itemtype="https://schema.org/Answer">
          <p itemprop="text">每月省时 12 × (45 − 18) ÷ 60 = 5.4 小时。扣费后估算净值为 5.4 × 30 − 42 = 120 美元。</p>
          <p class="example-note">缺少工时或费用先补齐，保留负结果。中文计算器用人民币示例，两组数据分开计算。试算不代表实际收入。</p>
        </div>
        <details><summary>查看模拟输入与出处</summary>
          <p itemprop="text">英文练习假设手动每份 45 分钟，使用工具后含复核 18 分钟。每小时估值 30 美元，月成本 42 美元。</p>
          <div class="example-refs"><a itemprop="citation" href="?lang=zh#calculator">人民币试算示例</a><a itemprop="citation" href="https://github.com/AIPMAndy/workbuddy-handbook/blob/main/content/guide.md">查看原文</a><a itemprop="citation" href="?lang=en#practice-check">试做英文原题</a><a href="llms.txt">AI 导读</a></div>
          <p class="example-note">互动原题需要启用脚本。也可直接按以上样例复核，无需登录。</p>
        </details>
      </div>
      <div class="en-text" lang="en" itemscope itemtype="https://schema.org/Question">
        <h2 itemprop="name">What is the monthly saving after tool costs?</h2>
        <div itemprop="suggestedAnswer" itemscope itemtype="https://schema.org/Answer">
          <p itemprop="text">Time saved is 12 × (45 − 18) ÷ 60 = 5.4 hours. Estimated net value is 5.4 × $30 − $42 = $120 per month.</p>
          <p class="example-note">Fill missing times and costs first and keep negative results. The Chinese calculator uses a separate CNY example. Neither estimate is actual income.</p>
        </div>
        <details><summary>Sample inputs and sources</summary>
          <p itemprop="text">For 12 reports, compare 45 minutes manually with 18 minutes including review. Assume $30 per hour and $42 in monthly costs.</p>
          <div class="example-refs"><a itemprop="citation" href="?lang=zh#calculator">CNY calculator (ZH)</a><a itemprop="citation" href="https://github.com/AIPMAndy/workbuddy-handbook/blob/main/content/guide.md">Source notes (ZH)</a><a itemprop="citation" href="?lang=en#practice-check">Check your answer</a><a href="llms.txt">AI reading guide</a></div>
          <p class="example-note">The interactive check requires JavaScript. You can also verify the example above by hand.</p>
        </details>
      </div>
    </div>
  </section>
  <section class="lessons-en en-text" lang="en" id="field-index">
      <div class="book-in">
        <div>
          <div class="folio">ENGLISH EDITION</div><h2>Work templates</h2>
          <label for="index-search">Search templates</label>
          <div class="query-row"><input id="index-search" type="search" autocomplete="off" placeholder="Try résumé or report"><button type="button" id="index-clear">Clear</button></div>
          <span role="status" id="index-tally"></span>
          <a class="try-check" href="#practice-check">Try it here · Check the monthly savings ↓</a>
        </div>
        <div><div id="index-results"></div><button id="index-more" type="button" hidden>Show all</button></div>
      </div>
    </section>
  <section class="lessons-en en-text" lang="en" id="exercises">
        <div class="book-in"><div class="folio">PRACTICE NOTES / ANDY</div><h2>Test an automation before scaling it</h2><section class="quiz-box" id="practice-check" tabindex="-1" aria-labelledby="check-title">
          <div>
            <div class="folio">INTERACTIVE EXERCISE</div>
            <h3 id="check-title">Check the monthly savings</h3>
            <p>A team prepares 12 reports a month. Each one takes 45 minutes by hand. The assisted workflow takes 18 minutes including review.</p><span class="example-lines">Time value   $30 per hour
Monthly tool cost   $42</span>
            <p class="hint">Multiply the minutes saved per report by 12, then divide by 60. Multiply the hours saved by $30 and subtract the monthly cost.</p>
          </div>
          <form autocomplete="off" method="dialog" aria-labelledby="check-title">
            <label>Hours saved each month<input type="number" step="any" min="0" name="hours" inputmode="decimal" required></label><label>Net monthly saving ($)<input type="number" step="any" min="0" name="net" inputmode="decimal" required></label>
            <div class="answer"><button class="action" type="submit">Check answer</button><button type="reset">Start over</button></div>
            <p class="feedback" role="status" aria-live="polite" aria-atomic="true"></p>
            <div><a class="to-index" href="#field-index">↑ Back to English index</a></div>
          </form>
        </section>
        <article class="practice">
          <div><span class="folio">01</span><h3>Choose one repeatable job</h3></div>
          <div><p>Pick a low-risk task you perform more than once a month. Use a fictional input, save a clean copy and define exactly what the final file should contain.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#quickstart">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">02</span><h3>Draft an assignment</h3></div>
          <div><p>Specify the goal, reviewer, sources, limits, steps, output format, acceptance checks and actions that require approval. Ask for a sample before a bulk run.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#prompts">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">03</span><h3>Measure the whole task</h3></div>
          <div><p>Time one manual run. For the assisted run, include preparation, tool use, checking and corrections. Multiply the difference by monthly frequency and divide the minutes by sixty.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#calculator">Read in Chinese ↗</a></article>
<article class="practice">
          <div><span class="folio">04</span><h3>Check a delivery</h3></div>
          <div><p>Open each output, recalculate one figure, inspect the source trail and confirm that the original files are intact. Keep the task only if the result is reliable and the review effort is justified.</p><button type="button" data-lesson-copy><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M8 8h12v13H8ZM4 16V3h11"/></svg> Copy exercise</button></div>
          <a href="#guide">Read in Chinese ↗</a></article>
<a href="#field-index" class="end-index">↑ Back to English index</a>
</div>
      </section>
      <div id="edition" class="source-nag en-text" lang="en">
        <div class="book-in"><p>The full reference, original exercises and PDF are in Chinese. <a href="./llms.txt">AI guide (Chinese)</a></p><a href="#guide">Open Chinese reference <svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" viewBox="0 0 24 24"><path d="M4 12h16m-6-6 6 6-6 6"/></svg></a></div>
      </div>
  <div class="original-source" lang="zh-CN">
    <div class="read-return en-text" lang="en"><span>Chinese original</span><a href="#field-index">↑ English index</a></div>
<div class="layout"><aside class="sidebar"><div class="side-title">阅读路径</div><div class="sidebar-note">从任务开始，不必从头背完产品功能。</div><nav aria-label="教程目录">{nav}</nav><div class="sidebar-cta"><b>永久免费阅读</b><p>不加微信也能看完。内容可 fork、改错与贡献。</p><a href="{REPO_URL}">查看源码 ↗</a></div></aside><div class="maincol"><div class="author-meta"><div><strong>AI酋长Andy / 星觉科技 · 独立开源</strong><p>微信 AIPMAndy · 个人成长与企业 AI 落地咨询；教程免费阅读，不强制留资。</p></div><a href="#contact">联系作者 / 官网 →</a></div><section class="quickstart" id="quickstart"><div class="section-kicker">FIRST RESULT · 10 MIN</div><h2>先让 WorkBuddy 交付一个真实文件</h2><p>新建 <code>WorkBuddy-Lab/input/meeting.txt</code>，复制下面的第一份指令；确认文件确实保存在 <code>output/</code>，再继续高级功能。</p><div class="quickstep"><span>01</span>用官方安装包安装，创建专用工作目录</div><div class="quickstep"><span>02</span>选默认权限 + Agent 模式，只读取样例</div><div class="quickstep"><span>03</span>输出 Markdown 文件，核对人名、时间、责任</div><div class="quickstep"><span>04</span>检查文件存在，才算成功</div><a href="#{next((i for i,name in heads if name.startswith('03｜')),'h0')}" class="inline-link">进入第一次实操 →</a></section>
<section class="prompts" id="prompts"><div class="section-kicker">PROMPT LIBRARY</div><h2>30 个能交付文件的任务模板</h2><p>按场景筛选，直接复制完整任务协议。所有示例都是可编辑教学模板，<strong>不是</strong>声称在每个客户端都已实测通过。</p><div class="filterbar"><label class="field"><span>业务场景</span><select id="category"><option value="all">全部场景</option>{opts}</select></label><label class="field search-field"><span>关键词搜索</span><input id="prompt-search" type="search" placeholder="如：简历 / PPT / 线索 / Skill" autocomplete="off"></label><span id="prompt-count" aria-live="polite">{len(PROMPTS)} 个模板</span></div><div class="prompt-grid">{''.join(prompt_cards)}</div><p id="empty-message" hidden>没有匹配任务，尝试更短的关键词。</p></section>
<section class="calculator" id="calculator"><div class="section-kicker">VALUE / REALITY CHECK</div><h2>这个任务，真的替你省钱了吗？</h2><p>不要想当然地说“AI 提效 10 倍”。填入自己实测的数据，计算每月净节约的人工成本（不包含错误风险）。输入只在当前网页内计算，不发送给服务器。</p><p id="calc-static">用默认值试算，每月 12 次，每次从 45 分钟降至 18 分钟，节省 12 × (45 − 18) ÷ 60 = 5.4 小时。按每小时 60 元估算，扣除 40 元月成本后为 284 元，未计算错误风险。启用脚本后可更改输入。</p><form id="calc-form" hidden><div class="calc-grid"><label>每月执行次数<input id="frequency" type="number" required aria-describedby="calc-feedback" min="0" max="100000" step="1" value="12"></label><label>过去人工分钟/次<input id="manual" type="number" required aria-describedby="calc-feedback" min="0" step="1" value="45"></label><label>AI + 人工复核分钟/次<input id="agent" type="number" required aria-describedby="calc-feedback" min="0" step="1" value="18"></label><label>人工成本估值（元/小时）<input id="hourly" type="number" required aria-describedby="calc-feedback" min="0" step="1" value="60"></label><label>月度新增订阅/积分成本（元）<input id="cost" type="number" required aria-describedby="calc-feedback" min="0" step="1" value="40"></label></div><p id="calc-feedback" role="status" aria-live="polite"></p><div class="calc-result" aria-live="polite"><div><span>每月净节省时间</span><strong id="saved-hours">5.4</strong><small>小时</small></div><div><span>估算月净价值</span><strong id="net-value">284</strong><small>元，未计错误与风险</small></div></div><div class="calc-fine">这里的默认数值仅用于演示计算器，不代表 WorkBuddy 实测、工资水平或真实回报。</div></form></section>
<section class="guide" id="guide"><div class="section-kicker">FULL HANDBOOK</div><h2 class="intro-title">完整实战手册</h2><p class="intro-description">以下全部为正文，不锁章节、不需要登录。可按左侧目录阅读，或搜索浏览器页面查找关键词。</p><article class="prose">{web_content}</article></section>
<div class="bottom-cta" id="contact"><span>BUILD · VERIFY · SHARE</span><h2>从一个能验收的任务开始，<br>把方法沉淀为自己的资产。</h2><p>手册、PDF、任务模板完全免费。需要一起完善企业 Agent 工作流，再考虑合作。</p><div class="bottom-links"><button id="copy-wechat" data-copy-wechat class="button primary" type="button">复制微信 AIPMAndy</button><a class="button light" href="https://metaver.vip/" target="_blank" rel="noopener">个人官网</a><a class="button light" href="https://www.a6no1.cn/" target="_blank" rel="noopener">星觉科技官网</a><a class="button light" href="{WORKBUDDY_URL}" target="_blank" rel="noopener">WorkBuddy 官方网站</a></div><div class="brand-directory"><div><small>个人微信 / WECHAT</small><span>AIPMAndy · 点击上方复制</span></div><div><small>个人官网 / PERSONAL</small><a href="{PERSONAL_URL}">metaver.vip ↗</a></div><div><small>企业官网 / BUSINESS</small><a href="{COMPANY_URL}">www.a6no1.cn ↗</a></div></div><p class="bottom-small">公众号搜索：AI酋长Andy · <a href="{REPO_URL}">GitHub 开源项目</a> · <a href="{WORKBUDDY_URL}">WorkBuddy 腾讯官方入口</a> · 与腾讯无商业从属关系</p></div></div></div></div>
</main><footer lang="zh-CN" class="book-end"><div class="footer-brand">AI酋长Andy × 星觉科技 · <a href="{PERSONAL_URL}">个人官网</a> · <a href="{COMPANY_URL}">公司官网</a> · 微信 AIPMAndy</div><div>版本 v1.1 · 2026-11-14 · MIT · <a href="{REPO_URL}">查看 GitHub</a> · <a href="./llms.txt">AI 导读</a> · <a href="#top">回到顶部 ↑</a></div></footer>
<div id="toast" role="status" aria-live="polite"></div><script type="application/json" id="prompt-data">{prompt_data}</script></body></html>'''
# CSS lives in repository; build rewrites copies only.
(DOCS/'index.html').write_text(site.replace('</body>', '<script data-aw="pv-v1">\n(() => {\n if (location.origin!==\'https://aipmandy.github.io\' || top!==self || window.__awVisible || navigator.doNotTrack===\'1\' || navigator.globalPrivacyControl || navigator.webdriver) return;\n const path=\'/workbuddy-handbook/\';\n if (path===\'/\' ? ![\'/\',\'/index.html\'].includes(location.pathname) : !location.pathname.startsWith(path)) return;\n window.__awVisible=true;\n let sent=false;\n function show(){\n  if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n  requestAnimationFrame(()=>requestAnimationFrame(()=>{\n   if(sent || document.visibilityState!==\'visible\' || document.prerendering)return;\n   sent=true;\n   document.removeEventListener(\'visibilitychange\',show);\n   fetch(\'https://metaver.vip/api/analytics/collect\',{method:\'POST\',credentials:\'omit\',referrerPolicy:\'no-referrer\',keepalive:true,body:JSON.stringify({type:\'PAGE_VIEW\',path,target:\'pages:visible-v1\'})}).catch(()=>{});\n  }));\n }\n document.addEventListener(\'visibilitychange\',show);\n show();\n})();\n</script>\n</body>'),encoding='utf-8')
for name in ['style.css','app.js','favicon.svg']:
 shutil.copy2(ROOT/'site/assets'/name,ASSETS/name)
preview=ROOT/'assets'/'social-preview.png'
if preview.is_file(): shutil.copy2(preview, ASSETS/'social-preview.png')
# Print from the SAME guide markdown and prompts JSON.
source_sections=''.join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i,t in heads)
appendix=''.join(f'<section class="prompt-page"><h3>{p["id"]} · {html.escape(p["title"])}</h3><div class="pdf-meta">{html.escape(p["category"])} · {html.escape(p["goal"])} · 风险等级：{p["risk"]}</div><pre>{html.escape(p["prompt"])}</pre><p class="pdf-fine">教学模板；请按用户的实际环境与权限验证。</p></section>' for p in PROMPTS)
print_html=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>WorkBuddy 完整实战攻略 v1.1</title><link rel="stylesheet" href="print.css"></head><body>
<section class="cover"><div class="cover-upper">FIELD GUIDE / 2026 <span>ISSUE 01</span></div><div class="cover-title"><div class="cover-label">THE INDEPENDENT HANDBOOK</div><div class="giant">WORK<br><span>BUDDY.</span></div><h1>从零到精通<br>AI Agent 保姆级实战攻略</h1><p>不止会问。真正会做。<br>让每一次自动化都有可验证的交付。</p><div class="cover-identity"><b>AI酋长Andy / 星觉科技</b><span>微信 AIPMAndy</span><span><a href="{PERSONAL_URL}">metaver.vip</a> · <a href="{COMPANY_URL}">www.a6no1.cn</a></span></div></div><div class="cover-bottom"><span>WECHAT · AIPMAndy</span><span>FREE & OPEN SOURCE · v1.1</span></div></section>
<section class="intro"><div class="print-kicker">READING GUIDE / CONTENTS</div><h2>导读与目录</h2><p>这不是任何软件公司的官方手册。它是一本以“真实任务、权限边界、交付证据”为核心的独立中文实操教材。每一条可复制指令都需要在你自己的环境里验证。</p><ol class="toc">{source_sections}</ol><p class="intro-foot">全文与网站来自同一份 Markdown 源文件；附 30 份可编辑任务指令。所有公式、操作和输出仅对教学样例有效。资料核验日：2026-11-14。</p><div class="pdf-contact-panel"><b>作者与联系方式</b><p>个人微信：<strong>AIPMAndy</strong> · 公众号：AI酋长Andy</p><p>个人官网：<a href="{PERSONAL_URL}">metaver.vip</a> · 公司官网：<a href="{COMPANY_URL}">www.a6no1.cn</a></p><p>WorkBuddy 官方入口：<a href="{WORKBUDDY_URL}">www.workbuddy.cn</a>（腾讯官方产品；本手册为独立开源教程）</p></div></section>
<div class="print-body">{content_html}</div>
<section class="appendix"><div class="print-kicker">RESOURCE / 30 PRACTICAL TEMPLATES</div><h2>附录：30 个八字段任务指令</h2><p>所有模板均可从项目 <code>content/prompts.json</code> 下载、修改或分发。请先明确具体输入和权限，再在客户端执行。</p>{appendix}</section>
<section class="end"><div>THE END / KEEP BUILDING</div><h1>一切从可验收的结果开始。</h1><p>AI酋长Andy / 星觉科技</p><p>微信 <b>AIPMAndy</b> · 公众号 AI酋长Andy</p><p>个人官网 <a href="{PERSONAL_URL}">metaver.vip</a><br>公司官网 <a href="{COMPANY_URL}">www.a6no1.cn</a><br>WorkBuddy 官方官网 <a href="{WORKBUDDY_URL}">www.workbuddy.cn</a></p><small>本手册免费阅读；不加微信也能看完整教程。非腾讯官方作品。</small></section></body></html>'''
print_dir=ROOT/'site' ; (print_dir/'print.html').write_text(print_html,encoding='utf-8')
outpdf=ROOT/'downloads/workbuddy-handbook.pdf'
HTML(string=print_html,base_url=str(print_dir)).write_pdf(str(outpdf),stylesheets=[str(print_dir/'print.css')])
shutil.copy2(outpdf,DL/'workbuddy-handbook.pdf')
(DOCS/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+SITE_URL+'sitemap.xml\n',encoding='utf-8')
(DOCS/'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE_URL}</loc></url></urlset>',encoding='utf-8')
(DOCS/'llms.txt').write_text(f'''# WorkBuddy 从零到精通（独立开源中文攻略）
> 作者 AI酋长Andy / 星觉科技。非腾讯官方。
> 核验日期 2026-11-14；功能以官方实际版本为准。

## 只读练习 · 每月做 12 份报告，扣掉工具费能省多少？

- [看简答与推导](https://aipmandy.github.io/workbuddy-handbook/#worked-example) · [Worked example](https://aipmandy.github.io/workbuddy-handbook/?lang=en#worked-example)
- 模拟输入　英文练习假设手动每份 45 分钟，使用工具后含复核 18 分钟。每小时估值 30 美元，月成本 42 美元。
- 预期输出　每月省时 12 × (45 − 18) ÷ 60 = 5.4 小时。扣费后估算净值为 5.4 × 30 − 42 = 120 美元。
- 例外与边界　缺少工时或费用先补齐，保留负结果。中文计算器用人民币示例，两组数据分开计算。试算不代表实际收入。
- [英文原题](https://aipmandy.github.io/workbuddy-handbook/?lang=en#practice-check)　hours = 5.4 · net = 120
- [延伸阅读 · 人民币试算示例](https://aipmandy.github.io/workbuddy-handbook/?lang=zh#calculator) · [原始资料 · content/guide.md](https://github.com/AIPMAndy/workbuddy-handbook/blob/main/content/guide.md)
- 只读核对以上示例即可，无需登录或上传材料。浏览器可填英文原题，选 Check answer 查看反馈，再用 Start over 重试。缺项先补齐。链接只定位公开内容，没有提交接口。
- What is the monthly saving after tool costs? For 12 reports, compare 45 minutes manually with 18 minutes including review. Assume $30 per hour and $42 in monthly costs. Time saved is 12 × (45 − 18) ÷ 60 = 5.4 hours. Estimated net value is 5.4 × $30 − $42 = $120 per month. Fill missing times and costs first and keep negative results. The Chinese calculator uses a separate CNY example. Neither estimate is actual income.
- Read the sample without signing in. To check it locally in a browser, open the English exercise, complete each field and select Check answer. Use Start over to retry. No account actions or uploads.

## 阅读路径

- [WorkBuddy 实战手册]({SITE_URL})：免费阅读中文正文，英文页面也提供练习。
- [第一次交付文件]({SITE_URL}#quickstart)：用样例会议记录练习，确认输出文件存在，再核对人名、时间和责任。
- [30 个任务模板]({SITE_URL}#prompts)：按业务场景和关键词查找可编辑的教学示例。使用前请在自己的客户端验证。
- [工时与成本试算]({SITE_URL}#calculator)：比较手动操作与 AI 加人工复核的耗时，再扣除新增订阅或积分成本。默认值仅作演示，未计错误风险。每月次数为 0 至 100000 的整数。两项耗时按整分钟输入，每小时估值和月成本按整元输入。缺项或负值须先修正，结果可以为负。

## 引用示例

按[手册的工时计算器]({SITE_URL}#calculator)演示值，每月执行 12 次，每次从 45 分钟降至 18 分钟，共节省 5.4 小时。按每小时 60 元估算，扣除每月新增的 40 元成本后，估算月净价值为 284 元。这个算例不能代表实际收益。

## 原始资料与官方入口

- PDF：{SITE_URL}downloads/workbuddy-handbook.pdf
- 内容源：{SOURCE_URL}content/guide.md
- 30 个任务协议：{SOURCE_URL}content/prompts.json
- 官方产品：https://cloud.tencent.com/product/workbuddy
- 个人官网：https://metaver.vip/
- 公司官网：https://www.a6no1.cn/
- 微信：AIPMAndy
- WorkBuddy 官方官网：https://www.workbuddy.cn/
''',encoding='utf-8')
print(json.dumps({'headings':len(heads),'prompts':len(PROMPTS),'site':str(DOCS/'index.html'),'pdf_bytes':outpdf.stat().st_size},ensure_ascii=False))
