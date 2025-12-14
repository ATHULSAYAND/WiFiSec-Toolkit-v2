#!/usr/bin/env python3
"""
WiFi Security Toolkit v2.1 - Complete Penetration Testing Suite
WITH WPA3 SUPPORT
Author: Your Name
GitHub: https://github.com/YOUR_USERNAME/WiFiSec-Toolkit
License: MIT
"""

import subprocess
import sys
import os
import re
import time
from datetime import datetime
import signal

class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

class WiFiSecurityToolkit:
    def __init__(self):
        self.version = "2.1"
        self.interface = None
        self.monitor_interface = None
        self.networks = []
        self.target = None
        
    def banner(self):
        banner = f"""{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   ██╗    ██╗██╗███████╗██╗    ███████╗███████╗ ██████╗             ║
║   ██║    ██║██║██╔════╝██║    ██╔════╝██╔════╝██╔════╝             ║
║   ██║ █╗ ██║██║█████╗  ██║    ███████╗█████╗  ██║                  ║
║   ██║███╗██║██║██╔══╝  ██║    ╚════██║██╔══╝  ██║                  ║
║   ╚███╔███╔╝██║██║     ██║    ███████║███████╗╚██████╗             ║
║    ╚══╝╚══╝ ╚═╝╚═╝     ╚═╝    ╚══════╝╚══════╝ ╚═════╝             ║
║                                                                      ║
║              WiFi Security Toolkit v{self.version}                        ║
║         Complete Penetration Testing Framework                      ║
║                  WITH WPA3 SUPPORT                                   ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
{Colors.RESET}
{Colors.YELLOW}[!] Educational & Authorized Security Testing Only{Colors.RESET}
{Colors.RED}[!] Unauthorized access is ILLEGAL{Colors.RESET}
"""
        print(banner)
    
    def print_status(self, message, status="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        symbols = {
            "success": (Colors.GREEN, "[+]"),
            "error": (Colors.RED, "[-]"),
            "warning": (Colors.YELLOW, "[!]"),
            "info": (Colors.BLUE, "[*]"),
            "question": (Colors.CYAN, "[?]")
        }
        color, symbol = symbols.get(status, (Colors.BLUE, "[*]"))
        
        if status == "question":
            return input(f"{color}{symbol}{Colors.RESET} [{timestamp}] {message}")
        else:
            print(f"{color}{symbol}{Colors.RESET} [{timestamp}] {message}")
    
    def check_root(self):
        if os.geteuid() != 0:
            self.print_status("Root privileges required!", "error")
            self.print_status("Run: sudo python3 wifi_analyzer.py", "info")
            sys.exit(1)
        self.print_status("Root privileges confirmed ✓", "success")
    
    def check_dependencies(self):
        self.print_status("Checking dependencies...", "info")
        required = ['airmon-ng', 'airodump-ng', 'aircrack-ng', 'iwconfig']
        missing = [t for t in required if subprocess.run(['which', t], capture_output=True).returncode != 0]
        
        if missing:
            self.print_status(f"Missing: {', '.join(missing)}", "error")
            self.print_status("Install: apt install aircrack-ng wireless-tools", "info")
            sys.exit(1)
        self.print_status("All dependencies satisfied ✓", "success")
    
    def get_interfaces(self):
        try:
            result = subprocess.run(['iwconfig'], capture_output=True, text=True, stderr=subprocess.STDOUT)
            return [line.split()[0] for line in result.stdout.split('\n') if 'IEEE 802.11' in line]
        except:
            return []
    
    def select_interface(self):
        interfaces = self.get_interfaces()
        if not interfaces:
            self.print_status("No wireless interfaces found!", "error")
            sys.exit(1)
        
        print(f"\n{Colors.BOLD}Wireless Interfaces:{Colors.RESET}")
        for i, iface in enumerate(interfaces, 1):
            print(f"  {Colors.GREEN}[{i}]{Colors.RESET} {iface}")
        
        while True:
            choice = self.print_status("Select interface: ", "question")
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(interfaces):
                    self.interface = interfaces[idx]
                    self.print_status(f"Selected: {self.interface}", "success")
                    return
            except:
                pass
            self.print_status("Invalid selection", "error")
    
    def enable_monitor_mode(self):
        self.print_status(f"Enabling monitor mode on {self.interface}...", "info")
        try:
            subprocess.run(['airmon-ng', 'check', 'kill'], capture_output=True)
            time.sleep(2)
            result = subprocess.run(['airmon-ng', 'start', self.interface], capture_output=True, text=True)
            
            for line in result.stdout.split('\n'):
                match = re.search(r'(\w+mon\w*)', line)
                if match and 'monitor mode' in line.lower():
                    self.monitor_interface = match.group(1)
                    break
            
            if not self.monitor_interface:
                self.monitor_interface = f"{self.interface}mon"
            
            self.print_status(f"Monitor mode: {self.monitor_interface} ✓", "success")
            time.sleep(2)
        except Exception as e:
            self.print_status(f"Failed: {e}", "error")
            sys.exit(1)
    
    def disable_monitor_mode(self):
        if self.monitor_interface:
            self.print_status("Disabling monitor mode...", "info")
            subprocess.run(['airmon-ng', 'stop', self.monitor_interface], capture_output=True)
            subprocess.run(['systemctl', 'restart', 'NetworkManager'], capture_output=True)
            self.print_status("Monitor mode disabled ✓", "success")
    
    def scan_networks(self, duration=30):
        self.print_status(f"Scanning for {duration} seconds...", "info")
        self.print_status("Press Ctrl+C to stop early", "warning")
        
        os.makedirs('captures', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = f'captures/scan_{timestamp}'
        
        try:
            cmd = ['timeout', str(duration), 'airodump-ng', '--write', output, 
                   '--output-format', 'csv', self.monitor_interface]
            subprocess.Popen(cmd).wait()
            
            csv_file = f'{output}-01.csv'
            if os.path.exists(csv_file):
                self.parse_networks(csv_file)
            else:
                self.print_status("No networks found", "warning")
        except KeyboardInterrupt:
            self.print_status("Scan interrupted", "warning")
        except Exception as e:
            self.print_status(f"Error: {e}", "error")
    
    def detect_wpa3(self, encryption, auth, cipher):
        if 'SAE' in auth.upper():
            return True
        if 'WPA3' in encryption.upper():
            return True
        if 'PSK' in auth.upper() and 'CCMP' in cipher.upper() and 'WPA2' not in encryption.upper():
            return None  # Possible transition
        return False
    
    def parse_networks(self, csv_file):
        try:
            with open(csv_file, 'r', errors='ignore') as f:
                content = f.read()
            
            ap_section = content.split('Station MAC')[0]
            self.networks = []
            
            for line in ap_section.split('\n'):
                if not line.strip() or 'BSSID' in line:
                    continue
                
                parts = [p.strip() for p in line.split(',')]
                if len(parts) >= 14 and parts[0]:
                    try:
                        wpa3_status = self.detect_wpa3(parts[5], parts[7], parts[6])
                        
                        if wpa3_status == True:
                            enc_label = "WPA3"
                        elif wpa3_status == None:
                            enc_label = "WPA2/WPA3"
                        elif 'WPA2' in parts[5]:
                            enc_label = "WPA2"
                        elif 'WPA' in parts[5] and 'WPA2' not in parts[5]:
                            enc_label = "WPA"
                        elif 'WEP' in parts[5]:
                            enc_label = "WEP"
                        elif 'OPN' in parts[5]:
                            enc_label = "Open"
                        else:
                            enc_label = parts[5]
                        
                        self.networks.append({
                            'id': len(self.networks) + 1,
                            'bssid': parts[0],
                            'channel': parts[3],
                            'encryption': enc_label,
                            'encryption_raw': parts[5],
                            'cipher': parts[6],
                            'auth': parts[7],
                            'power': parts[8],
                            'essid': parts[13] if parts[13] else '<Hidden>',
                            'wpa3': wpa3_status
                        })
                    except:
                        continue
            
            self.display_networks()
        except Exception as e:
            self.print_status(f"Parse error: {e}", "error")
    
    def display_networks(self):
        if not self.networks:
            self.print_status("No networks detected", "warning")
            return
        
        print(f"\n{Colors.BOLD}{'='*110}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}Networks Found: {len(self.networks)}{Colors.RESET}")
        print(f"{Colors.BOLD}{'='*110}{Colors.RESET}\n")
        
        header = f"{'ID':<4} {'ESSID':<25} {'BSSID':<18} {'CH':<4} {'PWR':<5} {'ENCRYPTION':<15} {'CIPHER':<8}"
        print(f"{Colors.BOLD}{header}{Colors.RESET}")
        print("-" * 110)
        
        for net in self.networks:
            if net['encryption'] == 'WPA3':
                color, emoji = Colors.MAGENTA, "🔒"
            elif net['encryption'] == 'WPA2/WPA3':
                color, emoji = Colors.CYAN, "🔐"
            elif net['encryption'] == 'WPA2':
                color, emoji = Colors.GREEN, "✓"
            elif net['encryption'] in ['WEP', 'Open']:
                color, emoji = Colors.RED, "❌"
            else:
                color, emoji = Colors.YELLOW, "⚠️"
            
            essid = net['essid'][:23]
            enc = f"{emoji} {net['encryption']}"
            row = f"{net['id']:<4} {essid:<25} {net['bssid']:<18} {net['channel']:<4} {net['power']:<5} {enc:<15} {net['cipher']:<8}"
            print(f"{color}{row}{Colors.RESET}")
        
        print(f"\n{Colors.BOLD}Legend:{Colors.RESET}")
        print(f"  {Colors.MAGENTA}🔒 WPA3{Colors.RESET} - Most Secure")
        print(f"  {Colors.CYAN}🔐 WPA2/WPA3{Colors.RESET} - Transition Mode")
        print(f"  {Colors.GREEN}✓ WPA2{Colors.RESET} - Secure")
        print(f"  {Colors.YELLOW}⚠️ WPA{Colors.RESET} - Vulnerable")
        print(f"  {Colors.RED}❌ WEP/Open{Colors.RESET} - Critical\n")
    
    def analyze_security(self):
        if not self.networks:
            self.print_status("No networks to analyze", "warning")
            return
        
        print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}Security Analysis{Colors.RESET}")
        print(f"{Colors.BOLD}{'='*80}{Colors.RESET}\n")
        
        wpa3 = sum(1 for n in self.networks if n['encryption'] == 'WPA3')
        wpa2_wpa3 = sum(1 for n in self.networks if n['encryption'] == 'WPA2/WPA3')
        wpa2 = sum(1 for n in self.networks if n['encryption'] == 'WPA2')
        wpa = sum(1 for n in self.networks if n['encryption'] == 'WPA')
        wep = sum(1 for n in self.networks if n['encryption'] == 'WEP')
        open_net = sum(1 for n in self.networks if n['encryption'] == 'Open')
        
        print(f"{Colors.BOLD}Distribution:{Colors.RESET}\n")
        print(f"  {Colors.MAGENTA}WPA3:{Colors.RESET} {wpa3}")
        print(f"  {Colors.CYAN}WPA2/WPA3:{Colors.RESET} {wpa2_wpa3}")
        print(f"  {Colors.GREEN}WPA2:{Colors.RESET} {wpa2}")
        print(f"  {Colors.YELLOW}WPA:{Colors.RESET} {wpa}")
        print(f"  {Colors.RED}WEP:{Colors.RESET} {wep}")
        print(f"  {Colors.RED}Open:{Colors.RESET} {open_net}")
        print(f"\n  {Colors.BOLD}WPA3 Adoption: {(wpa3/len(self.networks)*100):.1f}%{Colors.RESET}\n")
    
    def wpa3_info(self):
        print(f"\n{Colors.BOLD}{'='*80}{Colors.RESET}")
        print(f"{Colors.MAGENTA}{Colors.BOLD}WPA3 Information{Colors.RESET}")
        print(f"{Colors.BOLD}{'='*80}{Colors.RESET}\n")
        
        print(f"{Colors.BOLD}What is WPA3?{Colors.RESET}")
        print("  Latest WiFi security standard (2018)\n")
        
        print(f"{Colors.BOLD}Key Improvements:{Colors.RESET}\n")
        print(f"  {Colors.GREEN}1. SAE Authentication{Colors.RESET} - Protects against offline attacks")
        print(f"  {Colors.GREEN}2. Forward Secrecy{Colors.RESET} - Past traffic protected")
        print(f"  {Colors.GREEN}3. Stronger Encryption{Colors.RESET} - 192-bit security")
        print(f"  {Colors.GREEN}4. No Offline Cracking{Colors.RESET} - Can't capture & crack\n")
        
        print(f"{Colors.BOLD}Attack Resistance:{Colors.RESET}\n")
        print(f"  WPA2: {Colors.RED}Vulnerable{Colors.RESET} to dictionary attacks")
        print(f"  WPA3: {Colors.GREEN}Resistant{Colors.RESET} to offline attacks ✓\n")
    
    def capture_handshake(self, target_id):
        try:
            target = next((n for n in self.networks if n['id'] == target_id), None)
            if not target:
                self.print_status("Invalid ID", "error")
                return
            
            if target['encryption'] == 'WPA3':
                self.print_status("WPA3 detected!", "warning")
                self.print_status("WPA3 uses SAE - traditional handshake won't work", "error")
                print(f"\n{Colors.YELLOW}WPA3 cannot be cracked using traditional methods.{Colors.RESET}\n")
                return
            
            if 'WPA' not in target['encryption_raw']:
                self.print_status("Target must use WPA/WPA2", "error")
                return
            
            self.print_status(f"Target: {target['essid']}", "info")
            
            os.makedirs('captures', exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output = f"captures/hs_{target['essid']}_{timestamp}"
            
            self.print_status("Capturing... (Ctrl+C to stop)", "info")
            
            cmd = ['airodump-ng', '--bssid', target['bssid'], '--channel', 
                   target['channel'], '--write', output, self.monitor_interface]
            
            try:
                subprocess.Popen(cmd).wait()
            except KeyboardInterrupt:
                self.print_status("Capture stopped", "warning")
            
            cap_file = f"{output}-01.cap"
            if os.path.exists(cap_file):
                self.print_status(f"Saved: {cap_file}", "success")
        except Exception as e:
            self.print_status(f"Error: {e}", "error")
    
    def dictionary_attack(self, cap_file, wordlist, bssid):
        if not os.path.exists(cap_file) or not os.path.exists(wordlist):
            self.print_status("File not found", "error")
            return
        
        self.print_status("Starting attack...", "info")
        self.print_status("Note: Only works on WPA/WPA2", "warning")
        
        try:
            subprocess.run(['aircrack-ng', '-w', wordlist, '-b', bssid, cap_file])
        except KeyboardInterrupt:
            self.print_status("Attack stopped", "warning")
    
    def create_wordlist(self):
        print(f"\n{Colors.BOLD}Wordlist Generator{Colors.RESET}\n")
        print("1. Common passwords")
        print("2. Number combinations")
        
        choice = self.print_status("Select: ", "question")
        
        if choice == '1':
            os.makedirs('wordlists', exist_ok=True)
            wordlist = "wordlists/common.txt"
            
            common = ["password", "123456", "qwerty", "admin", "wifi", "router"]
            passwords = []
            for pwd in common:
                passwords.extend([pwd, pwd.capitalize(), f"{pwd}123", f"{pwd}2024"])
            
            with open(wordlist, 'w') as f:
                for pwd in sorted(set(passwords)):
                    f.write(pwd + '\n')
            
            self.print_status(f"Created: {wordlist} ({len(set(passwords))} entries)", "success")
    
    def generate_report(self):
        if not self.networks:
            self.print_status("No data", "warning")
            return
        
        os.makedirs('reports', exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report = f'reports/report_{timestamp}.txt'
        
        with open(report, 'w') as f:
            f.write("="*80 + "\n")
            f.write("WiFi Security Report (WPA3 Analysis)\n")
            f.write("="*80 + "\n\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Networks: {len(self.networks)}\n\n")
            
            for net in self.networks:
                f.write(f"Network: {net['essid']}\n")
                f.write(f"  BSSID: {net['bssid']}\n")
                f.write(f"  Encryption: {net['encryption']}\n")
                f.write(f"  Channel: {net['channel']}\n\n")
        
        self.print_status(f"Report: {report}", "success")
    
    def cleanup(self, signum=None, frame=None):
        print(f"\n\n{Colors.YELLOW}[*] Cleaning up...{Colors.RESET}")
        self.disable_monitor_mode()
        sys.exit(0)
    
    def main_menu(self):
        while True:
            print(f"\n{Colors.BOLD}{'='*60}{Colors.RESET}")
            print(f"{Colors.CYAN}{Colors.BOLD}Main Menu{Colors.RESET}")
            print(f"{Colors.BOLD}{'='*60}{Colors.RESET}\n")
            
            print(f"{Colors.BOLD}1.{Colors.RESET} Scan networks")
            print(f"{Colors.BOLD}2.{Colors.RESET} Security analysis")
            print(f"{Colors.BOLD}3.{Colors.RESET} WPA3 info")
            print(f"{Colors.BOLD}4.{Colors.RESET} Capture handshake")
            print(f"{Colors.BOLD}5.{Colors.RESET} Dictionary attack")
            print(f"{Colors.BOLD}6.{Colors.RESET} Create wordlist")
            print(f"{Colors.BOLD}7.{Colors.RESET} Generate report")
            print(f"{Colors.BOLD}8.{Colors.RESET} Exit")
            
            choice = self.print_status("Option: ", "question")
            
            if choice == '1':
                dur = self.print_status("Duration (30): ", "question") or "30"
                self.scan_networks(int(dur))
            elif choice == '2':
                self.analyze_security()
            elif choice == '3':
                self.wpa3_info()
            elif choice == '4':
                if not self.networks:
                    self.print_status("Scan first", "warning")
                    continue
                tid = int(self.print_status("Target ID: ", "question"))
                self.capture_handshake(tid)
            elif choice == '5':
                cap = self.print_status("Capture file: ", "question")
                wl = self.print_status("Wordlist: ", "question")
                bssid = self.print_status("BSSID: ", "question")
                self.dictionary_attack(cap, wl, bssid)
            elif choice == '6':
                self.create_wordlist()
            elif choice == '7':
                self.generate_report()
            elif choice == '8':
                self.cleanup()
    
    def run(self):
        signal.signal(signal.SIGINT, self.cleanup)
        self.banner()
        
        print(f"\n{Colors.RED}{Colors.BOLD}⚠️  LEGAL WARNING ⚠️{Colors.RESET}")
        print(f"{Colors.YELLOW}Educational & authorized testing only.{Colors.RESET}\n")
        
        response = input(f"{Colors.CYAN}Authorization? (yes/no): {Colors.RESET}")
        if response.lower() != 'yes':
            sys.exit(0)
        
        self.check_root()
        self.check_dependencies()
        self.select_interface()
        self.enable_monitor_mode()
        
        try:
            self.main_menu()
        except Exception as e:
            self.print_status(f"Error: {e}", "error")
            self.cleanup()

if __name__ == "__main__":
    try:
        toolkit = WiFiSecurityToolkit()
        toolkit.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!] Interrupted{Colors.RESET}")
        sys.exit(0)
