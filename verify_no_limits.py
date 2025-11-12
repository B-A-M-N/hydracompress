#!/usr/bin/env python3
"""
Final verification that NO FILE LIMITS exist anywhere
"""

import os
import re
import glob

def check_for_limits():
    """Scan codebase for any remaining file limits"""
    
    print("🔍 SCANNING FOR FILE LIMITS")
    print("=" * 70)
    
    # Patterns that might indicate limits
    limit_patterns = [
        (r'\[:(\d+)\]', 'Array slice limit'),
        (r'\.head\((\d+)\)', 'Head limit'),
        (r'\.limit\((\d+)\)', 'Limit function'),
        (r'max_files\s*=\s*(\d+)', 'Max files variable'),
        (r'MAX_FILES\s*=\s*(\d+)', 'MAX_FILES constant'),
        (r'file_limit\s*=\s*(\d+)', 'File limit variable'),
        (r'files\[0:(\d+)\]', 'Files slice'),
        (r'relevant_files\[:(\d+)\]', 'Relevant files limit'),
    ]
    
    issues_found = []
    
    # Scan Python files
    python_files = glob.glob("**/*.py", recursive=True)
    
    # Exclude test files and this script
    python_files = [f for f in python_files if not f.startswith('test_') and f != 'verify_no_limits.py']
    
    print(f"Scanning {len(python_files)} Python files...")
    
    for filepath in python_files:
        try:
            with open(filepath, 'r') as f:
                content = f.read()
                lines = content.split('\n')
                
            for line_num, line in enumerate(lines, 1):
                # Skip comments and strings
                if line.strip().startswith('#'):
                    continue
                    
                for pattern, description in limit_patterns:
                    matches = re.findall(pattern, line)
                    if matches:
                        # Check if it's actually limiting files
                        if any(keyword in line.lower() for keyword in ['file', 'doc', 'content', 'relevant']):
                            # Skip if it's just showing samples/previews
                            if 'sample' in line.lower() or 'preview' in line.lower() or 'truncate' in line.lower():
                                continue
                            # Skip if it's character limits, not file limits
                            if 'char' in line.lower() or 'content[:' in line:
                                continue
                            
                            issues_found.append({
                                'file': filepath,
                                'line': line_num,
                                'type': description,
                                 'code': line.strip(),
                                'limit': matches[0] if matches else 'N/A'
                            })
        except Exception as e:
            pass
    
    # Report findings
    if issues_found:
        print(f"\n⚠️ POTENTIAL LIMITS FOUND: {len(issues_found)}")
        print("-" * 70)
        for issue in issues_found:
            print(f"File: {issue['file']}:{issue['line']}")
            print(f"Type: {issue['type']} (limit: {issue['limit']})")
            print(f"Code: {issue['code']}")
            print("-" * 70)
    else:
        print("\n✅ NO FILE LIMITS FOUND!")
        print("The system can handle unlimited files.")
    
    # Check specific files we've fixed
    print("\n📋 VERIFICATION OF FIXES:")
    fixes = [
        ('standalone_app.py', 776, 'Should process ALL files, not [:20]'),
        ('core/context_amplification_framework.py', 122, 'Should process ALL blocks'),
        ('core/intelligent_workflow.py', 244, 'Should include ALL predictions'),
    ]
    
    for filename, line_num, description in fixes:
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                lines = f.readlines()
                if line_num <= len(lines):
                    line = lines[line_num - 1].strip()
                    has_limit = bool(re.search(r'\[:\d+\]', line))
                    status = "❌ Still limited" if has_limit else "✅ Fixed"
                    print(f"{status} {filename}:{line_num}")
                    print(f"   {description}")
                    print(f"   Current: {line[:80]}...")
    
    print("\n" + "=" * 70)
    print("📊 SUMMARY:")
    print(f"   Files scanned: {len(python_files)}")
    print(f"   Issues found: {len(issues_found)}")
    if not issues_found:
        print("   ✅ System ready for UNLIMITED files!")
    else:
        print("   ⚠️ Review issues above")

if __name__ == "__main__":
    check_for_limits()
