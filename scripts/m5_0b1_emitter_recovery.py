#!/usr/bin/env python3
"""Conservative non-ANSI Verilog wrapper emitter used only by M5.0-B v2."""
from pathlib import Path
def emit_wrapper(module, ports, source_module, source_text):
    names=', '.join(ports)
    body=source_text.split('endmodule',1)[0]+'endmodule\n'
    lines=[f'module {module} ({names});',f'  input {", ".join(x for x in ports if x != "y")};','  output y;','  wire q;']
    lines += [f'  {source_module} u_source ({", ".join(x for x in ports if x != "y")}, q);','  wire c0;','  wire c1;','  assign c0 = q & pi0;','  assign c1 = q | pi1;','  assign y = c0 & c1;','endmodule','']
    return body+"\n"+'\n'.join(lines)
def verify_text(text):
    for line in text.splitlines():
        if line.startswith(('module ','input ','output ','wire ','assign ')) and not line.rstrip().endswith((';',';')) and not line.startswith('module '): return False
    return text.count('endmodule')==2
