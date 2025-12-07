#!/usr/bin/env python
"""Script to analyze coverage.xml and find uncovered code paths."""

import xml.etree.ElementTree as ET
from collections import defaultdict

def analyze_coverage():
    tree = ET.parse('coverage.xml')
    root = tree.getroot()
    
    # Collect uncovered lines by file
    uncovered_files = []
    
    for package in root.findall('.//package'):
        pkg_name = package.get('name')
        pkg_rate = float(package.get('line-rate'))
        
        # Skip test files - we want to focus on source files
        if 'tests' in pkg_name:
            continue
            
        for cls in package.findall('.//class'):
            filename = cls.get('filename')
            line_rate = float(cls.get('line-rate'))
            
            # Get uncovered lines
            uncovered_lines = []
            for line in cls.findall('.//line'):
                if line.get('hits') == '0':
                    uncovered_lines.append(int(line.get('number')))
            
            if uncovered_lines:
                uncovered_files.append({
                    'package': pkg_name,
                    'filename': filename,
                    'line_rate': line_rate,
                    'uncovered_lines': uncovered_lines,
                    'uncovered_count': len(uncovered_lines)
                })
    
    # Sort by number of uncovered lines (most first)
    uncovered_files.sort(key=lambda x: x['uncovered_count'], reverse=True)
    
    # Print top 30 files with most uncovered lines
    print("=" * 80)
    print("TOP 30 FILES WITH MOST UNCOVERED LINES")
    print("=" * 80)
    for item in uncovered_files[:30]:
        print(f"\n{item['filename']}")
        print(f"  Coverage: {item['line_rate']*100:.1f}%")
        print(f"  Uncovered lines ({item['uncovered_count']}): {item['uncovered_lines'][:20]}{'...' if len(item['uncovered_lines']) > 20 else ''}")

    # Group by package for summary
    print("\n" + "=" * 80)
    print("PACKAGES SORTED BY LINE RATE (LOW TO HIGH)")
    print("=" * 80)
    
    packages = {}
    for pkg in root.findall('.//package'):
        name = pkg.get('name')
        if 'tests' in name:
            continue
        rate = float(pkg.get('line-rate'))
        packages[name] = rate
    
    for name, rate in sorted(packages.items(), key=lambda x: x[1])[:20]:
        print(f"{name}: {rate*100:.1f}%")

if __name__ == '__main__':
    analyze_coverage()
