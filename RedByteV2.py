#!/usr/bin/env python3

import socket
import urllib.request
import urllib.parse
import json
import hashlib
import base64
import subprocess
import platform
import os
import re
import sys
import time


# ============================================================
# RED BYTE
# OSINT / NETWORK TOOLKIT
# ============================================================

VERSION = "2.0"

RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BLUE = "\033[94m"
WHITE = "\033[97m"
GRAY = "\033[90m"
RESET = "\033[0m"
BOLD = "\033[1m"


# ============================================================
# BASIC FUNCTIONS
# ============================================================

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input(f"\n{GRAY}Press ENTER to continue...{RESET}")


def banner():
    print(f"""
{RED}{BOLD}
██████╗ ███████╗██████╗     ██████╗ ██╗   ██╗████████╗███████╗
██╔══██╗██╔════╝██╔══██╗    ██╔══██╗╚██╗ ██╔╝╚══██╔══╝██╔════╝
██████╔╝█████╗  ██║  ██║    ██████╔╝ ╚████╔╝    ██║   █████╗
██╔══██╗██╔══╝  ██║  ██║    ██╔══██╗  ╚██╔╝     ██║   ██╔══╝
██║  ██║███████╗██████╔╝    ██████╔╝   ██║      ██║   ███████╗
╚═╝  ╚═╝╚══════╝╚═════╝     ╚═════╝    ╚═╝      ╚═╝   ╚══════╝
{RESET}
{CYAN}OSINT / NETWORK TOOLKIT{RESET}
{GRAY}Version {VERSION}{RESET}
""")


def get_target():
    target = input(f"{CYAN}Target: {RESET}").strip()

    if target.startswith("http://"):
        target = target[7:]

    if target.startswith("https://"):
        target = target[8:]

    target = target.split("/")[0]
    return target


# ============================================================
# 1. IP LOOKUP
# ============================================================

def ip_lookup():
    clear()
    banner()

    target = input(f"{CYAN}IP address: {RESET}").strip()

    if not target:
        return

    try:
        url = f"https://ipinfo.io/{urllib.parse.quote(target)}/json"

        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())

        print(f"\n{GREEN}IP INFORMATION{RESET}")
        print("-" * 45)

        for key, value in data.items():
            print(f"{YELLOW}{key:<15}{RESET}: {value}")

    except Exception as e:
        print(f"{RED}Lookup failed: {e}{RESET}")

    pause()


# ============================================================
# 2. DNS LOOKUP
# ============================================================

def dns_lookup():
    clear()
    banner()

    domain = get_target()

    if not domain:
        return

    print(f"\n{GREEN}DNS INFORMATION{RESET}")
    print("-" * 45)

    try:
        addresses = socket.getaddrinfo(domain, None)

        ips = sorted(
            set(
                result[4][0]
                for result in addresses
            )
        )

        for ip in ips:
            print(f"{CYAN}IP:{RESET} {ip}")

    except Exception as e:
        print(f"{RED}DNS lookup failed: {e}{RESET}")

    try:
        hostname = socket.gethostbyaddr(
            socket.gethostbyname(domain)
        )

        print(f"\n{CYAN}Hostname:{RESET} {hostname[0]}")

    except Exception:
        pass

    pause()


# ============================================================
# 3. WHOIS LOOKUP
# ============================================================

def whois_lookup():
    clear()
    banner()

    domain = get_target()

    if not domain:
        return

    print(f"\n{YELLOW}WHOIS information requires a WHOIS server/API.{RESET}")

    servers = {
        ".com": "whois.verisign-grs.com",
        ".net": "whois.verisign-grs.com",
        ".org": "whois.pir.org",
        ".info": "whois.afilias.net",
        ".biz": "whois.biz",
    }

    server = None

    for suffix, whois_server in servers.items():
        if domain.endswith(suffix):
            server = whois_server
            break

    if not server:
        print(f"{RED}No built-in WHOIS server for this domain extension.{RESET}")
        pause()
        return

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((server, 43))
        sock.send((domain + "\r\n").encode())

        response = b""

        while True:
            data = sock.recv(4096)

            if not data:
                break

            response += data

        sock.close()

        print("\n" + response.decode(errors="ignore"))

    except Exception as e:
        print(f"{RED}WHOIS failed: {e}{RESET}")

    pause()


# ============================================================
# 4. USERNAME SEARCH
# ============================================================

def username_search():
    clear()
    banner()

    username = input(f"{CYAN}Username: {RESET}").strip()

    if not username:
        return

    sites = {
        "GitHub": f"https://github.com/{username}",
        "Reddit": f"https://www.reddit.com/user/{username}",
        "GitLab": f"https://gitlab.com/{username}",
        "Pinterest": f"https://www.pinterest.com/{username}/",
        "Twitch": f"https://www.twitch.tv/{username}",
        "YouTube": f"https://www.youtube.com/@{username}",
    }

    print()

    for name, url in sites.items():
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(
                request,
                timeout=5
            ) as response:

                status = response.status

                if status == 200:
                    print(
                        f"{GREEN}[FOUND]{RESET} "
                        f"{name}: {url}"
                    )
                else:
                    print(
                        f"{YELLOW}[?]{RESET} "
                        f"{name}: HTTP {status}"
                    )

        except Exception:
            print(
                f"{RED}[NOT FOUND/ERROR]{RESET} "
                f"{name}"
            )

    pause()


# ============================================================
# 5. DOMAIN RECON
# ============================================================

def domain_recon():
    clear()
    banner()

    domain = get_target()

    if not domain:
        return

    print(f"\n{GREEN}DOMAIN RECON{RESET}")
    print("-" * 50)

    try:
        ip = socket.gethostbyname(domain)

        print(f"{CYAN}Domain:{RESET} {domain}")
        print(f"{CYAN}IP:{RESET} {ip}")

    except Exception as e:
        print(f"{RED}Could not resolve domain: {e}{RESET}")

    try:
        url = "https://" + domain

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(
            request,
            timeout=10
        ) as response:

            print(f"{CYAN}Status:{RESET} {response.status}")
            print(f"{CYAN}URL:{RESET} {response.url}")

    except Exception as e:
        print(f"{YELLOW}HTTPS check failed: {e}{RESET}")

    pause()


# ============================================================
# 6. PORT CHECKER
# ============================================================

def port_checker():
    clear()
    banner()

    host = input(f"{CYAN}Host/IP: {RESET}").strip()

    try:
        port = int(input(f"{CYAN}Port: {RESET}"))

    except ValueError:
        print(f"{RED}Invalid port.{RESET}")
        pause()
        return

    print(f"\nChecking {host}:{port}...\n")

    try:
        sock = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        sock.settimeout(2)

        result = sock.connect_ex((host, port))
        sock.close()

        if result == 0:
            print(
                f"{GREEN}[OPEN]{RESET} "
                f"{host}:{port}"
            )
        else:
            print(
                f"{RED}[CLOSED/UNREACHABLE]{RESET} "
                f"{host}:{port}"
            )

    except Exception as e:
        print(f"{RED}Error: {e}{RESET}")

    pause()


# ============================================================
# 7. PING / TRACEROUTE
# ============================================================

def ping_traceroute():
    clear()
    banner()

    host = get_target()

    if not host:
        return

    print(f"\n{CYAN}1.{RESET} Ping")
    print(f"{CYAN}2.{RESET} Traceroute")

    choice = input(f"\n{CYAN}Choice: {RESET}").strip()

    if choice == "1":
        command = (
            ["ping", "-n", "4", host]
            if platform.system() == "Windows"
            else ["ping", "-c", "4", host]
        )

    elif choice == "2":
        command = (
            ["tracert", host]
            if platform.system() == "Windows"
            else ["traceroute", host]
        )

    else:
        return

    try:
        subprocess.run(command)

    except FileNotFoundError:
        print(
            f"{RED}The required command is not installed "
            f"on this system.{RESET}"
        )

    pause()


# ============================================================
# 8. HTTP HEADERS
# ============================================================

def http_headers():
    clear()
    banner()

    target = input(
        f"{CYAN}Website URL: {RESET}"
    ).strip()

    if not target.startswith(("http://", "https://")):
        target = "https://" + target

    try:
        request = urllib.request.Request(
            target,
            method="HEAD",
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(
            request,
            timeout=10
        ) as response:

            print(f"\n{GREEN}HTTP HEADERS{RESET}")
            print("-" * 55)

            for key, value in response.headers.items():
                print(
                    f"{YELLOW}{key}{RESET}: {value}"
                )

    except Exception as e:
        print(f"{RED}Request failed: {e}{RESET}")

    pause()


# ============================================================
# 9. HASH GENERATOR
# ============================================================

def hash_generator():
    clear()
    banner()

    text = input(
        f"{CYAN}Text to hash: {RESET}"
    )

    encoded = text.encode()

    print(f"\n{GREEN}HASHES{RESET}")
    print("-" * 55)

    print(
        f"{YELLOW}MD5:{RESET}    "
        f"{hashlib.md5(encoded).hexdigest()}"
    )

    print(
        f"{YELLOW}SHA1:{RESET}   "
        f"{hashlib.sha1(encoded).hexdigest()}"
    )

    print(
        f"{YELLOW}SHA256:{RESET} "
        f"{hashlib.sha256(encoded).hexdigest()}"
    )

    print(
        f"{YELLOW}SHA512:{RESET} "
        f"{hashlib.sha512(encoded).hexdigest()}"
    )

    pause()


# ============================================================
# 10. METADATA READER
# ============================================================

def metadata_reader():
    clear()
    banner()

    path = input(
        f"{CYAN}File path: {RESET}"
    ).strip()

    if not os.path.isfile(path):
        print(f"{RED}File not found.{RESET}")
        pause()
        return

    try:
        stat = os.stat(path)

        print(f"\n{GREEN}FILE INFORMATION{RESET}")
        print("-" * 55)

        print(f"{CYAN}Name:{RESET} {os.path.basename(path)}")
        print(f"{CYAN}Size:{RESET} {stat.st_size} bytes")
        print(f"{CYAN}Absolute path:{RESET} {os.path.abspath(path)}")
        print(f"{CYAN}Modified:{RESET} {time.ctime(stat.st_mtime)}")
        print(f"{CYAN}Created:{RESET} {time.ctime(stat.st_ctime)}")

        with open(path, "rb") as file:
            sha256 = hashlib.sha256()

            while True:
                chunk = file.read(8192)

                if not chunk:
                    break

                sha256.update(chunk)

        print(f"{CYAN}SHA256:{RESET} {sha256.hexdigest()}")

    except Exception as e:
        print(f"{RED}Could not read file: {e}{RESET}")

    pause()


# ============================================================
# 11. QR GENERATOR
# ============================================================

def qr_generator():
    clear()
    banner()

    data = input(
        f"{CYAN}Text/URL for QR code: {RESET}"
    ).strip()

    try:
        import qrcode

    except ImportError:
        print(
            f"{RED}The QR library is not installed.{RESET}"
        )
        print(
            f"{YELLOW}Install it with:{RESET} "
            f"pip install qrcode"
        )
        pause()
        return

    filename = input(
        f"{CYAN}Output filename [redbyte_qr.png]: {RESET}"
    ).strip()

    if not filename:
        filename = "redbyte_qr.png"

    try:
        image = qrcode.make(data)
        image.save(filename)

        print(
            f"\n{GREEN}QR code saved to:{RESET} "
            f"{filename}"
        )

    except Exception as e:
        print(f"{RED}Failed: {e}{RESET}")

    pause()


# ============================================================
# 12. URL ANALYZER
# ============================================================

def url_analyzer():
    clear()
    banner()

    url = input(
        f"{CYAN}URL: {RESET}"
    ).strip()

    if not url:
        return

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "https://" + url

    try:
        parsed = urllib.parse.urlparse(url)

        print(f"\n{GREEN}URL ANALYSIS{RESET}")
        print("-" * 55)

        print(f"{CYAN}Scheme:{RESET}   {parsed.scheme}")
        print(f"{CYAN}Hostname:{RESET} {parsed.hostname}")
        print(f"{CYAN}Port:{RESET}     {parsed.port}")
        print(f"{CYAN}Path:{RESET}     {parsed.path}")
        print(f"{CYAN}Query:{RESET}    {parsed.query}")
        print(f"{CYAN}Fragment:{RESET} {parsed.fragment}")

        if parsed.query:
            print(f"\n{YELLOW}Query Parameters:{RESET}")

            parameters = urllib.parse.parse_qs(
                parsed.query
            )

            for key, value in parameters.items():
                print(f"  {key} = {value}")

    except Exception as e:
        print(f"{RED}Invalid URL: {e}{RESET}")

    pause()


# ============================================================
# 13. SUBDOMAIN FINDER
# ============================================================

def subdomain_finder():
    clear()
    banner()

    domain = get_target()

    if not domain:
        return

    subdomains = [
        "www",
        "mail",
        "ftp",
        "api",
        "dev",
        "test",
        "staging",
        "blog",
        "shop",
        "app",
        "admin",
        "portal",
        "support",
        "docs",
        "cdn",
        "status",
        "login",
        "static",
        "media",
        "vpn",
    ]

    print(
        f"\n{CYAN}Checking common subdomains...{RESET}\n"
    )

    found = 0

    for subdomain in subdomains:
        hostname = f"{subdomain}.{domain}"

        try:
            ip = socket.gethostbyname(hostname)

            print(
                f"{GREEN}[FOUND]{RESET} "
                f"{hostname} -> {ip}"
            )

            found += 1

        except socket.gaierror:
            pass

    print(
        f"\n{CYAN}Found:{RESET} {found}"
    )

    pause()


# ============================================================
# 14. NETWORK CONNECTIONS
# ============================================================

def network_connections():
    clear()
    banner()

    print(f"{GREEN}CURRENT NETWORK CONNECTIONS{RESET}\n")

    try:
        if platform.system() == "Windows":
            subprocess.run(
                ["netstat", "-ano"]
            )
        else:
            subprocess.run(
                ["netstat", "-tunap"]
            )

    except FileNotFoundError:
        try:
            subprocess.run(["ss", "-tunap"])

        except FileNotFoundError:
            print(
                f"{RED}No network connection utility "
                f"was found.{RESET}"
            )

    pause()


# ============================================================
# 15. SYSTEM INFORMATION
# ============================================================

def system_information():
    clear()
    banner()

    print(f"{GREEN}SYSTEM INFORMATION{RESET}")
    print("-" * 55)

    print(
        f"{CYAN}Operating System:{RESET} "
        f"{platform.system()}"
    )

    print(
        f"{CYAN}OS Version:{RESET} "
        f"{platform.version()}"
    )

    print(
        f"{CYAN}Architecture:{RESET} "
        f"{platform.machine()}"
    )

    print(
        f"{CYAN}Processor:{RESET} "
        f"{platform.processor()}"
    )

    print(
        f"{CYAN}Python:{RESET} "
        f"{platform.python_version()}"
    )

    print(
        f"{CYAN}Hostname:{RESET} "
        f"{socket.gethostname()}"
    )

    try:
        local_ip = socket.gethostbyname(
            socket.gethostname()
        )

        print(
            f"{CYAN}Local IP:{RESET} "
            f"{local_ip}"
        )

    except Exception:
        pass

    pause()


# ============================================================
# MENU
# ============================================================

def menu():
    while True:
        clear()
        banner()

        print(f"{WHITE}{BOLD}TOOLS{RESET}\n")

        print(f"{CYAN} 1.{RESET} IP Lookup")
        print(f"{CYAN} 2.{RESET} DNS Lookup")
        print(f"{CYAN} 3.{RESET} WHOIS Lookup")
        print(f"{CYAN} 4.{RESET} Username Search")
        print(f"{CYAN} 5.{RESET} Domain Recon")
        print(f"{CYAN} 6.{RESET} Port Checker")
        print(f"{CYAN} 7.{RESET} Ping / Traceroute")
        print(f"{CYAN} 8.{RESET} HTTP Headers")
        print(f"{CYAN} 9.{RESET} Hash Generator")
        print(f"{CYAN}10.{RESET} Metadata Reader")
        print(f"{CYAN}11.{RESET} QR Generator")
        print(f"{CYAN}12.{RESET} URL Analyzer")
        print(f"{CYAN}13.{RESET} Subdomain Finder")
        print(f"{CYAN}14.{RESET} Network Connections")
        print(f"{CYAN}15.{RESET} System Information")
        print(f"{RED} 0.{RESET} Exit")

        print()

        choice = input(
            f"{RED}RED BYTE{RESET} {CYAN}> {RESET}"
        ).strip()

        tools = {
            "1": ip_lookup,
            "2": dns_lookup,
            "3": whois_lookup,
            "4": username_search,
            "5": domain_recon,
            "6": port_checker,
            "7": ping_traceroute,
            "8": http_headers,
            "9": hash_generator,
            "10": metadata_reader,
            "11": qr_generator,
            "12": url_analyzer,
            "13": subdomain_finder,
            "14": network_connections,
            "15": system_information,
        }

        if choice == "0":
            clear()
            print(f"{RED}RED BYTE shutting down...{RESET}")
            time.sleep(1)
            break

        if choice in tools:
            try:
                tools[choice]()

            except KeyboardInterrupt:
                print(
                    f"\n{YELLOW}Operation cancelled.{RESET}"
                )
                time.sleep(1)

            except Exception as e:
                print(
                    f"\n{RED}Unexpected error: {e}{RESET}"
                )
                pause()

        else:
            print(
                f"{RED}Invalid option.{RESET}"
            )
            time.sleep(1)


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    try:
        menu()

    except KeyboardInterrupt:
        clear()
        print(f"{RED}RED BYTE terminated.{RESET}")
        sys.exit(0)