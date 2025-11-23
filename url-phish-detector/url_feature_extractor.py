import re
import math
from collections import Counter
from urllib.parse import urlparse

# ----------------------------
# 🔹 Feature Extraction Helpers
# ----------------------------

def contains_ip(url):
    if not isinstance(url, str): return 0
    return 1 if re.search(r'(?:\d{1,3}\.){3}\d{1,3}', url) else 0

def has_at_symbol(url):
    return 1 if isinstance(url, str) and '@' in url else 0

def num_digits(url):
    return sum(ch.isdigit() for ch in (url or ""))

def entropy_of_string(s):
    if not isinstance(s, str) or len(s) == 0:
        return 0.0
    counts = Counter(s)
    probs = [c / len(s) for c in counts.values()]
    return -sum(p * math.log2(p) for p in probs if p > 0)

def has_http_prefix(url):
    if not isinstance(url, str): return 0
    u = url.lower()
    if u.startswith("http://"): return 2
    if u.startswith("https://"): return 1
    return 0

def has_port(url):
    return 1 if re.search(r':\d{2,5}(?:/|$)', url or "") else 0

def path_depth(url):
    if not isinstance(url, str): return 0
    parts = re.split(r'://', url, maxsplit=1)
    remainder = parts[1] if len(parts) > 1 else parts[0]
    remainder = remainder.split('?', 1)[0].split('#', 1)[0]
    path = '/'.join(remainder.split('/')[1:])
    if path == "": return 0
    return len([p for p in path.split('/') if p])

def tld_legitimacy_prob(url):
    if not isinstance(url, str): return 1.0
    safe_tlds = ['.com', '.org', '.edu', '.gov', '.net']
    risky_tlds = ['.xyz', '.top', '.club', '.info', '.link']
    for tld in safe_tlds:
        if url.endswith(tld): return 1.0
    for tld in risky_tlds:
        if url.endswith(tld): return 0.4
    return 0.8

def has_obfuscation(url):
    if not isinstance(url, str): return 0
    if "%" in url or "@" in url or "xn--" in url:
        return 1
    return 0

def count_special_chars(url):
    return sum(1 for ch in (url or "") if not ch.isalnum())

def is_https(url):
    return 1 if isinstance(url, str) and url.lower().startswith("https://") else 0

def url_length(url):
    return len(url or "")

def no_of_subdomains(url):
    try:
        domain = urlparse(url).netloc
        if not domain: return 0
        return domain.count('.') - 1
    except:
        return 0

def is_domain_ip(url):
    domain = urlparse(url).netloc
    return 1 if re.fullmatch(r'(?:\d{1,3}\.){3}\d{1,3}', domain) else 0

# ----------------------------
# 🔹 Main Extraction Function
# ----------------------------

def extract_features_from_url(url: str):
    return {
        "ContainsIP": contains_ip(url),
        "HasAtSymbol": has_at_symbol(url),
        "NumDigits": num_digits(url),
        "Entropy": entropy_of_string(url),
        "HasHTTPPrefix": has_http_prefix(url),
        "HasPort": has_port(url),
        "PathDepth": path_depth(url),
        "IsHTTPS": is_https(url),
        "URLLength": url_length(url),
        "NoOfSubDomain": no_of_subdomains(url),
        "NoOfOtherSpecialCharsInURL": count_special_chars(url),
        "IsDomainIP": is_domain_ip(url),
        "TLDLegitimateProb": tld_legitimacy_prob(url),
        "HasObfuscation": has_obfuscation(url),
    }

# ----------------------------
# 🔹 Self-test block
# ----------------------------
if __name__ == "__main__":
    sample_urls = [
        "https://www.google.com",
        "http://192.168.0.45/login",
        "http://secure-update-paypal.com/verify",
        "https://b4nky-z9x7qj.example",
        "http://www.example.com/%2F%78%61%62%63",
        "http://xn--example%2ecom",
    ]

    for u in sample_urls:
        print(f"\nURL: {u}")
        print(extract_features_from_url(u))

