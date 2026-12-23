# -*- coding: utf-8 -*-
"""
প্রবেশপত্র (Admit card) ও আসন বিন্যাস (Seat plan) চেকার
=========================================================
এই স্ক্রিপ্ট প্রতিদিন একবার চলবে (GitHub Actions দিয়ে, দুপুর ১২টায়, বাংলাদেশ সময়)।

কী করে:
  ১. প্রতিটা বিশ্ববিদ্যালয়ের অফিশিয়াল ভর্তির পাতা খোলে।
  ২. পাতার লেখায় "প্রবেশপত্র" / "Admit card" আর "আসন বিন্যাস" / "Seat plan"
     শব্দ খোঁজে, এবং একই জায়গায় এ বছরের সেশন (২০২৬-২৭) আর "ডাউনলোড" শব্দও আছে কি না দেখে।
  ৩. নিশ্চিত হলে তবেই admission.html-এ ওই বিশ্ববিদ্যালয়ের কার্ডের লেখা বদলায়,
     আর প্রবেশপত্র খুললে অফিশিয়াল ডাউনলোড পাতার লিংক দেখায়।
  ৪. "ফলের অপেক্ষায়" তালিকার পরীক্ষাগুলোর ফল প্রকাশ হলো কি না খোঁজে (পরীক্ষা শেষ হওয়ার পরে)।
     সব ইউনিটের ফল প্রকাশ হলে লাইনটা "সম্পন্ন পরীক্ষা ও প্রকাশিত ফল" অংশে চলে যায়।

নিরাপত্তার নিয়ম (খুব জরুরি):
  - পাতা না খুললে বা ভুল এলে কার্ডে কিছুই বদলায় না।
  - আন্দাজে কখনো "ডাউনলোড চলছে" লেখে না। নোটিশ পাওয়া গেলে আর ঘোষিত শুরুর দিন
    পার হলে তবেই "এখন ডাউনলোড করা যাচ্ছে" লেখে।
  - কার্ড শুধু সামনে এগোয়, পেছনে যায় না (একবার "খোলা" লিখলে আর মুছে না)।
  - বাইরের কোনো লাইব্রেরি লাগে না, শুধু Python-এর নিজের জিনিস (urllib, re, datetime)।

চালানোর নিয়ম (নিজের কম্পিউটারে পরীক্ষা করতে):
    python python/admit_check.py html/admission.html
"""

import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------
# ১. বিশ্ববিদ্যালয়ের তালিকা
#    pages  = কোন কোন অফিশিয়াল পাতা দেখা হবে
#    start  = প্রবেশপত্র ডাউনলোড শুরুর ঘোষিত দিন (জানা থাকলে), নইলে None
#    note   = আমার জন্য মনে রাখার কথা
# ---------------------------------------------------------------
UNIVERSITIES = {
    "JU": {
        "pages": ["https://juniv-admission.org/"],
        "link": "https://juniv-admission.org/",
        "start": "2026-12-25",
        "note": "এই ঠিকানাটা আমি নিজে খুলে মিলিয়ে দেখতে পারিনি; লাইভে নেওয়ার আগে মিলিয়ে নিতে হবে।",
    },
    "BUP": {
        "pages": ["https://admission.bup.edu.bd/Admission/Home"],
        "link": "https://admission.bup.edu.bd/Admission/Home",
        "start": "2027-01-11",
        "note": "পাতায় নোটিশের শিরোনাম সাধারণ লেখা হিসেবে থাকে, স্ক্রিপ্ট পড়তে পারে।",
    },
    "CU": {
        "pages": ["https://admission.cu.ac.bd/"],
        "link": "https://admission.cu.ac.bd/",
        "start": None,
        "note": "পাতাটা JavaScript দিয়ে তৈরি, সাধারণ স্ক্রিপ্ট ভেতরের লেখা দেখতে পায় না। তাই সম্ভবত কিছুই পাবে না।",
    },
    "BMU": {
        "pages": ["https://www.bmu.edu.bd/"],
        "link": None,  # মেরিটাইমের প্রবেশপত্রের পাতার ঠিকানা এখনো জানি না; জানলে এখানে বসাতে হবে
        "start": None,
        "note": "নোটিশের শিরোনাম পড়া যায়, কিন্তু ভেতরের লেখা JavaScript দিয়ে আসে।",
    },
    "RU": {
        "pages": ["https://admission.ru.ac.bd/"],
        "link": "https://admission.ru.ac.bd/",
        "start": None,
        "note": "রাবির ভর্তির পোর্টাল।",
    },
}

# ---------------------------------------------------------------
# ২. কোন শব্দ খোঁজা হবে
# ---------------------------------------------------------------
ADMIT_WORDS = r"প্রবেশপত্র|admit\s*card"
SEAT_WORDS = r"আসন\s*বিন্যাস|seat\s*plan"
DOWNLOAD_WORDS = r"ডাউনলোড|download"
# এ বছরের সেশন চেনার জন্য (পুরোনো বছরের নোটিশ যেন ভুল করে না ধরে)
SESSION_WORDS = r"2026\s*[-–]\s*(?:20)?27|২০২৬\s*[-–]\s*(?:২০)?২৭"
# "পরে জানানো হবে" ধরনের কথা থাকলে ধরব না
LATER_WORDS = r"পরে\s*জানানো\s*হবে|ঘোষণা\s*করা\s*হবে|will\s*be\s*announced|to\s*be\s*announced|\bTBA\b|not\s*yet|শীঘ্রই|coming\s*soon"

WINDOW = 200  # শব্দটার আগে-পরে কত অক্ষর পর্যন্ত দেখব

# কার্ডের অবস্থা: সংখ্যা যত বড়, তত এগিয়ে। কার্ড শুধু বড় সংখ্যার দিকে যায়।
RANK = {"none": 0, "date": 1, "notice": 2, "open": 3}

MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_BN = ["জানুয়ারি", "ফেব্রুয়ারি", "মার্চ", "এপ্রিল", "মে", "জুন", "জুলাই", "আগস্ট",
             "সেপ্টেম্বর", "অক্টোবর", "নভেম্বর", "ডিসেম্বর"]
BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def today_dhaka():
    """বাংলাদেশ সময়ে আজকের তারিখ (UTC + ৬ ঘণ্টা)।"""
    return (datetime.now(timezone.utc) + timedelta(hours=6)).date()


def date_text(d):
    """তারিখকে ইংরেজি আর বাংলা লেখায় বদলায়, যেমন 25 Dec 2026 / ২৫ ডিসেম্বর ২০২৬।"""
    en = f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"
    bn = f"{d.day} {MONTHS_BN[d.month - 1]} {d.year}".translate(BN_DIGITS)
    return en, bn


def fetch_text(url):
    """
    একটা পাতা খুলে শুধু লেখাটুকু ফেরত দেয়।
    কোনো সমস্যা হলে None ফেরত দেয় (তখন কার্ডে কিছুই বদলাবে না)।
    """
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site notice checker)"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
    except Exception as err:
        print(f"   পাতা খোলেনি: {url} ({err})")
        return None
    # script আর style বাদ দিই, তারপর সব HTML ট্যাগ সরিয়ে শুধু লেখা রাখি
    raw = re.sub(r"<script.*?</script>|<style.*?</style>", " ", raw, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", raw)
    text = re.sub(r"\s+", " ", text)
    return text


def found_notice(text, key_words):
    """
    লেখার ভেতরে key_words (যেমন "প্রবেশপত্র") খোঁজে।
    প্রতিবার পেলে তার আশেপাশের অংশে এ বছরের সেশন আর "ডাউনলোড" শব্দ আছে কি না দেখে।
    দুটোই থাকলে আর "পরে জানানো হবে" না থাকলে True।
    """
    for m in re.finditer(key_words, text, flags=re.I):
        part = text[max(0, m.start() - WINDOW): m.end() + WINDOW]
        if (re.search(SESSION_WORDS, part)
                and re.search(DOWNLOAD_WORDS, part, flags=re.I)
                and not re.search(LATER_WORDS, part, flags=re.I)):
            return True
    return False


def set_card(html, uni, field, state, en_text, bn_text):
    """
    admission.html-এর ভেতরে একটা বিশ্ববিদ্যালয়ের কার্ডে প্রবেশপত্র বা আসন বিন্যাসের লাইন বদলায়।
    field = "admit" অথবা "seat"
    কার্ড পেছনে যায় না: নতুন অবস্থা আগের চেয়ে এগিয়ে না থাকলে কিছুই বদলায় না।
    """
    card = re.search(r'<article class="admit"[^>]*data-admit="%s".*?</article>' % uni, html, flags=re.S)
    if not card:
        print(f"   {uni}: কার্ড খুঁজে পাইনি, কিছু বদলাইনি")
        return html
    block = card.group(0)
    old_state = re.search(r'data-state-%s="(\w+)"' % field, block).group(1)
    if RANK[state] <= RANK.get(old_state, 0):
        return html  # আগের চেয়ে এগোয়নি, তাই কিছু করার নেই
    new = re.sub(r'data-state-%s="\w+"' % field, f'data-state-{field}="{state}"', block)
    new = re.sub(r'(<span data-f="%s-en">).*?(</span>)' % field, lambda m: m.group(1) + en_text + m.group(2), new, flags=re.S)
    new = re.sub(r'(<span data-f="%s-bn">).*?(</span>)' % field, lambda m: m.group(1) + bn_text + m.group(2), new, flags=re.S)
    print(f"   {uni}: {field} → {state}")
    return html.replace(block, new)


def show_link(html, uni, url):
    """প্রবেশপত্র খুললে কার্ডে অফিশিয়াল ডাউনলোড পাতার লিংক দেখায়।"""
    if not url:
        return html
    card = re.search(r'<article class="admit"[^>]*data-admit="%s".*?</article>' % uni, html, flags=re.S)
    if not card:
        return html
    block = card.group(0)
    new = block.replace('data-f="linkbox" hidden>', 'data-f="linkbox">')
    new = re.sub(r'(<a data-f="link" href=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), new)
    return html.replace(block, new)


def check_all(html, get_text=fetch_text, today=None):
    """সব বিশ্ববিদ্যালয় একে একে দেখে, বদলানো HTML ফেরত দেয়।"""
    today = today or today_dhaka()
    seen_en, seen_bn = date_text(today)
    for uni, info in UNIVERSITIES.items():
        print(f"{uni} দেখছি...")
        texts = [t for t in (get_text(u) for u in info["pages"]) if t]
        if not texts:
            print(f"   {uni}: কোনো পাতা পড়া যায়নি, কার্ড আগের মতোই থাকল")
            continue
        all_text = " ".join(texts)

        # প্রবেশপত্র
        if found_notice(all_text, ADMIT_WORDS):
            start = info["start"]
            if start and today >= datetime.strptime(start, "%Y-%m-%d").date():
                html = set_card(html, uni, "admit", "open",
                                f"Download open now (official notice seen {seen_en})",
                                f"এখন ডাউনলোড করা যাচ্ছে (অফিশিয়াল নোটিশ দেখা গেছে {seen_bn})")
                html = show_link(html, uni, info.get("link"))
            else:
                html = set_card(html, uni, "admit", "notice",
                                f"Official notice published (seen {seen_en}). Check the university's site",
                                f"অফিশিয়াল নোটিশ প্রকাশ হয়েছে (দেখা গেছে {seen_bn})। বিশ্ববিদ্যালয়ের সাইটে দেখুন")
        else:
            print(f"   {uni}: প্রবেশপত্রের নিশ্চিত নোটিশ পাইনি")

        # আসন বিন্যাস
        if found_notice(all_text, SEAT_WORDS):
            html = set_card(html, uni, "seat", "open",
                            f"Published (official notice seen {seen_en})",
                            f"প্রকাশ হয়েছে (অফিশিয়াল নোটিশ দেখা গেছে {seen_bn})")
        else:
            print(f"   {uni}: আসন বিন্যাসের নিশ্চিত নোটিশ পাইনি")
    return html


# ---------------------------------------------------------------
# ৩. ফল প্রকাশ খোঁজা ("ফলের অপেক্ষায়" তালিকার প্রতিটা লাইনের জন্য)
#    পরীক্ষার শেষ দিন পার হলে তবেই খোঁজা হয়।
#    একাধিক ইউনিট থাকলে সবগুলোর ফল পাওয়া গেলে তবেই "সম্পন্ন" অংশে যায়।
#    আবদুল্লাহ নিজে পাশ করল কি না, সেটা রোল নম্বর ছাড়া জানা যায় না; সেটা পরে হাতে বসানো হবে।
# ---------------------------------------------------------------
RESULT_WORDS = r"ফলাফল|ফল\s*প্রকাশ|result"

# প্রতিটা বিশ্ববিদ্যালয়ের ফলের খবর কোন পাতায় দেখা হবে
RESULT_PAGES = {
    "DU": ["https://admission.eis.du.ac.bd/"],
    "JU": ["https://juniv-admission.org/"],
    "BUP": ["https://admission.bup.edu.bd/Admission/Home"],
    "CU": ["https://admission.cu.ac.bd/"],
    "BMU": ["https://www.bmu.edu.bd/"],
    "RU": ["https://admission.ru.ac.bd/"],
}


def unit(bn, en):
    """ইউনিটের নাম খোঁজার নিয়ম, যেমন 'এ' ইউনিট / A unit। (সি১ বা C1 ভুল করে ধরে না)"""
    return r"[‘'\"]?%s[’'\"]?\s*ইউনিট|\b%s\s*unit\b" % (bn, en)


# "ফলের অপেক্ষায়" তালিকার প্রতিটা লাইন: কোন বিশ্ববিদ্যালয়, কোন কোন ইউনিটের ফল লাগবে
RESULTS = {
    "w-du-sci": ("DU", [r"বিজ্ঞান\s*ইউনিট|science\s*unit"]),
    "w-du-arts": ("DU", [r"কলা,?\s*আইন|arts,?\s*law"]),
    "w-up-du": ("DU", [r"ব্যবসায়\s*শিক্ষা|business\s*studies"]),
    "w-up-ju": ("JU", [unit("ই", "E"), r"আইবিএ[-\s]*জেইউ|IBA[-\s]*JU", unit("এ", "A"), unit("বি", "B"), unit("সি", "C")]),
    "w-up-bup1": ("BUP", [r"FASS|Arts\s*and\s*Social", r"FSSS|Security\s*and\s*Strategic"]),
    "w-up-bup2": ("BUP", [r"FBS|Business\s*Studies", r"BBA\s*\(?General"]),
    "w-up-cu": ("CU", [unit("সি", "C"), unit("ডি", "D")]),
    "w-up-bmu": ("BMU", [r"FMGP|Maritime\s*Law|মেরিটাইম\s*ল", r"FSA|Port\s*Management|পোর্ট"]),
    "w-up-ru": ("RU", [unit("বি", "B"), unit("সি", "C"), unit("এ", "A")]),
}


def found_result(text, unit_re):
    """'ফলাফল' শব্দের আশেপাশে এ বছরের সেশন আর ওই ইউনিটের নাম থাকলে True।"""
    for m in re.finditer(RESULT_WORDS, text, flags=re.I):
        part = text[max(0, m.start() - WINDOW): m.end() + WINDOW]
        if (re.search(SESSION_WORDS, part)
                and re.search(unit_re, part, flags=re.I)
                and not re.search(LATER_WORDS, part, flags=re.I)):
            return True
    return False


def check_results(html, get_text=fetch_text, today=None):
    today = today or today_dhaka()
    seen_en, seen_bn = date_text(today)
    cache = {}  # একই পাতা দুবার না খোলার জন্য
    for li_id, (uni, units) in RESULTS.items():
        item = re.search(r'<li [^>]*id="%s".*?</li>' % li_id, html, flags=re.S)
        if not item:
            continue
        block = item.group(0)
        if 'data-res-state="published"' in block:
            continue  # আগেই সম্পন্ন
        after = re.search(r'data-res-after="([\d-]+)"', block).group(1)
        if today <= datetime.strptime(after, "%Y-%m-%d").date():
            continue  # পরীক্ষা এখনো শেষ হয়নি
        print(f"{li_id}: ফল খুঁজছি...")
        if uni not in cache:
            texts = [t for t in (get_text(u) for u in RESULT_PAGES[uni]) if t]
            cache[uni] = " ".join(texts) if texts else None
        text = cache[uni]
        if not text:
            print(f"   {li_id}: পাতা পড়া যায়নি, কিছু বদলাইনি")
            continue
        found = set(x for x in re.search(r'data-res-found="([\d,]*)"', block).group(1).split(",") if x)
        for i, unit_re in enumerate(units):
            if str(i) not in found and found_result(text, unit_re):
                found.add(str(i))
        new = re.sub(r'data-res-found="[\d,]*"', 'data-res-found="%s"' % ",".join(sorted(found)), block)
        if len(found) == len(units):
            new = new.replace('data-res-state="pending"', 'data-res-state="published"')
            new = re.sub(r'(data-f="chip-en">).*?(</span>)', r'\1Result published\2', new)
            new = re.sub(r'(data-f="chip-bn">).*?(</span>)', r'\1ফল প্রকাশিত\2', new)
            new = re.sub(r'(data-f="res-en">).*?(</span>)', lambda m: m.group(1) + f"Result published (official notice seen {seen_en}). Abdullah's own result: to be added" + m.group(2), new)
            new = re.sub(r'(data-f="res-bn">).*?(</span>)', lambda m: m.group(1) + f"ফল প্রকাশ হয়েছে (অফিশিয়াল নোটিশ দেখা গেছে {seen_bn})। আবদুল্লাহর নিজের ফল: পরে যোগ হবে" + m.group(2), new)
            print(f"   {li_id}: সব ইউনিটের ফল পাওয়া গেছে → সম্পন্ন")
        elif found:
            print(f"   {li_id}: {len(found)}টি ইউনিটের ফল পাওয়া গেছে, বাকি আছে")
        html = html.replace(block, new)
    return html


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "html/admission.html"
    with open(path, encoding="utf-8") as f:
        html = f.read()
    new_html = check_all(html)
    new_html = check_results(new_html)
    if new_html != html:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_html)
        print("admission.html বদলানো হয়েছে।")
    else:
        print("কিছু বদলায়নি।")


if __name__ == "__main__":
    main()
