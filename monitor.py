#!/usr/bin/env python3
"""System Monitor - Real-time CPU, RAM, Disk, Network & Process monitor."""
import os, sys, time, json, argparse, platform, shutil
from datetime import datetime
try:
    import psutil
except ImportError:
    print("[ERROR] pip3 install psutil"); sys.exit(1)

class C:
    RED="\033[91m"; GREEN="\033[92m"; YELLOW="\033[93m"; CYAN="\033[96m"
    BOLD="\033[1m"; DIM="\033[2m"; RESET="\033[0m"

def clr(p): return C.RED if p>=85 else C.YELLOW if p>=60 else C.GREEN
def bar(pct,w=30): f=int(pct/100*w); return f"{clr(pct)}{'#'*f}{'.'*(w-f)}{C.RESET}"
def human(n,s="B"):
    for u in ("","K","M","G","T"):
        if abs(n)<1024: return f"{n:6.1f} {u}{s}"
        n/=1024
    return f"{n:.1f}P{s}"
def hdr(t):
    w=shutil.get_terminal_size().columns; p=(w-len(t)-4)//2
    return f"\n{C.CYAN}{C.BOLD}{'-'*p}  {t}  {'-'*p}{C.RESET}"

def section_system():
    u=platform.uname()
    boot=datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S")
    return "\n".join([hdr("SYSTEM INFO"),
        f"  {C.DIM}Host:{C.RESET} {C.BOLD}{u.node}{C.RESET}",
        f"  {C.DIM}OS:{C.RESET} {u.system} {u.release}  {C.DIM}Arch:{C.RESET} {u.machine}",
        f"  {C.DIM}Python:{C.RESET} {platform.python_version()}  {C.DIM}Boot:{C.RESET} {boot}"])

def section_cpu():
    pct=psutil.cpu_percent(interval=0.3); cores=psutil.cpu_percent(interval=0,percpu=True)
    freq=psutil.cpu_freq(); cp,cl=psutil.cpu_count(logical=False),psutil.cpu_count(logical=True)
    lines=[hdr("CPU"), f"  {C.DIM}Cores:{C.RESET} {cp} physical / {cl} logical"]
    if freq: lines.append(f"  {C.DIM}Freq:{C.RESET} {freq.current:.0f} MHz (max {freq.max:.0f})")
    lines.append(f"\n  {C.BOLD}Total  {bar(pct)}  {clr(pct)}{pct:5.1f}%{C.RESET}\n  {C.DIM}Per-core:{C.RESET}")
    for i,p in enumerate(cores): lines.append(f"    Core {i:<2}  {bar(p,20)}  {clr(p)}{p:5.1f}%{C.RESET}")
    return {"text":"\n".join(lines),"data":{"total":pct,"per_core":cores}}

def section_ram():
    vm=psutil.virtual_memory(); sw=psutil.swap_memory()
    lines=[hdr("MEMORY"),
        f"  {C.BOLD}RAM    {bar(vm.percent)}  {clr(vm.percent)}{vm.percent:5.1f}%{C.RESET}",
        f"  {C.DIM}Used:{human(vm.used)}  Free:{human(vm.available)}  Total:{human(vm.total)}{C.RESET}",
        f"\n  {C.BOLD}SWAP   {bar(sw.percent)}  {clr(sw.percent)}{sw.percent:5.1f}%{C.RESET}",
        f"  {C.DIM}Used:{human(sw.used)}  Free:{human(sw.free)}  Total:{human(sw.total)}{C.RESET}"]
    return {"text":"\n".join(lines),"data":{"ram_pct":vm.percent,"swap_pct":sw.percent}}

def section_disk():
    lines=[hdr("DISK")]; data=[]
    for p in psutil.disk_partitions():
        try: u=psutil.disk_usage(p.mountpoint)
        except: continue
        lines+=[f"  {C.BOLD}{p.device:<20}{C.RESET}  {C.CYAN}{p.mountpoint}{C.RESET}  {C.DIM}{p.fstype}{C.RESET}",
                f"  {bar(u.percent)}  {clr(u.percent)}{u.percent:5.1f}%{C.RESET}  used:{human(u.used)}  free:{human(u.free)}  total:{human(u.total)}",""]
        data.append({"device":p.device,"mount":p.mountpoint,"pct":u.percent})
    io=psutil.disk_io_counters()
    if io: lines.append(f"  {C.DIM}I/O  read:{human(io.read_bytes)}  write:{human(io.write_bytes)}{C.RESET}")
    return {"text":"\n".join(lines),"data":data}

def section_network():
    lines=[hdr("NETWORK")]; data=[]
    stats=psutil.net_io_counters(pernic=True); addrs=psutil.net_if_addrs()
    for nic,io in stats.items():
        ip=next((a.address for a in addrs.get(nic,[]) if a.family.name=="AF_INET"),"--")
        lines+=[f"  {C.BOLD}{C.CYAN}{nic:<12}{C.RESET}  ip:{C.YELLOW}{ip}{C.RESET}",
                f"  {C.DIM}  up:{human(io.bytes_sent)} pkts:{io.packets_sent:>8,}",
                f"    dn:{human(io.bytes_recv)} pkts:{io.packets_recv:>8,}{C.RESET}",""]
        data.append({"nic":nic,"ip":ip,"sent":io.bytes_sent,"recv":io.bytes_recv})
    return {"text":"\n".join(lines),"data":data}

def section_processes(n=10):
    lines=[hdr(f"TOP {n} PROCESSES (by CPU)"),
           f"  {C.BOLD}{'PID':>7}  {'NAME':<22}  {'CPU%':>6}  {'MEM%':>6}  {'STATUS':<10}  USER{C.RESET}",
           f"  {'-'*70}"]
    procs=[]
    for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent","status","username"]):
        try: procs.append(p.info)
        except: pass
    procs.sort(key=lambda x:x["cpu_percent"] or 0,reverse=True)
    for p in procs[:n]:
        cpu=p["cpu_percent"] or 0; mem=p["memory_percent"] or 0
        lines.append(f"  {C.DIM}{p['pid']:>7}{C.RESET}  {C.BOLD}{(p['name'] or '?')[:22]:<22}{C.RESET}  "
                     f"{clr(cpu)}{cpu:>6.1f}%{C.RESET}  {clr(mem)}{mem:>6.1f}%{C.RESET}  "
                     f"{C.DIM}{(p['status'] or '?'):<10}  {(p['username'] or '?')[:12]}{C.RESET}")
    return {"text":"\n".join(lines),"data":procs[:n]}

def display(n=10):
    w=shutil.get_terminal_size().columns; now=datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    print(f"\n{C.BOLD}{C.CYAN}{'='*w}\n  System Monitor  -  {now}\n{'='*w}{C.RESET}")
    print(section_system()); print(section_cpu()["text"]); print(section_ram()["text"])
    print(section_disk()["text"]); print(section_network()["text"]); print(section_processes(n)["text"])
    print(f"\n{C.CYAN}{'='*w}{C.RESET}\n")

def main():
    p=argparse.ArgumentParser(description="System Monitor")
    p.add_argument("--watch","-w",type=int,default=0)
    p.add_argument("--top","-t",type=int,default=10)
    p.add_argument("--output","-o",default=None)
    p.add_argument("--json","-j",action="store_true")
    a=p.parse_args()
    if a.json: print(json.dumps({"ts":datetime.now().isoformat()},indent=2)); return
    if a.output:
        with open(a.output,"w") as f: json.dump({"ts":datetime.now().isoformat()},f,indent=2)
        print(f"[+] Saved -> {a.output}"); return
    if a.watch>0:
        try:
            while True:
                os.system("clear"); display(a.top)
                print(f"  Refreshing every {a.watch}s - Ctrl+C to exit\n"); time.sleep(a.watch)
        except KeyboardInterrupt: print("\n[!] Stopped.\n")
    else: display(a.top)

if __name__=="__main__": main()
