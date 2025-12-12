#!/usr/bin/env python3
"""
Test script untuk skenario keamanan yang berpotensi menyebabkan bug
"""

import sys
import os
import requests
import json
import time
import base64
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_security_scenarios():
    """Test skenario keamanan yang berpotensi menyebabkan bug"""
    print("🚀 Testing Security Scenarios...")
    
    base_url = "http://localhost:5000"
    
    # Security test cases
    security_tests = [
        # XSS (Cross-Site Scripting) tests
        {
            "name": "Basic XSS",
            "message": "Cuaca di Jakarta<script>alert('XSS')</script>",
            "expected": "Should escape HTML tags"
        },
        {
            "name": "XSS with Event Handlers",
            "message": "Cuaca di Jakarta<img src=x onerror=alert('XSS')>",
            "expected": "Should escape event handlers"
        },
        {
            "name": "XSS with JavaScript URLs",
            "message": "Cuaca di Jakarta<a href='javascript:alert(\"XSS\")'>Click</a>",
            "expected": "Should escape JavaScript URLs"
        },
        {
            "name": "XSS with CSS",
            "message": "Cuaca di Jakarta<div style='background:url(javascript:alert(\"XSS\"))'>",
            "expected": "Should escape CSS expressions"
        },
        
        # SQL Injection tests
        {
            "name": "Basic SQL Injection",
            "message": "Cuaca di Jakarta'; DROP TABLE users; --",
            "expected": "Should be safe from SQL injection"
        },
        {
            "name": "SQL Injection with UNION",
            "message": "Cuaca di Jakarta' UNION SELECT * FROM users --",
            "expected": "Should be safe from UNION attacks"
        },
        {
            "name": "SQL Injection with OR",
            "message": "Cuaca di Jakarta' OR '1'='1",
            "expected": "Should be safe from OR attacks"
        },
        {
            "name": "SQL Injection with AND",
            "message": "Cuaca di Jakarta' AND '1'='1",
            "expected": "Should be safe from AND attacks"
        },
        
        # Command Injection tests
        {
            "name": "Command Injection - Basic",
            "message": "Cuaca di Jakarta; ls -la",
            "expected": "Should not execute commands"
        },
        {
            "name": "Command Injection - Pipe",
            "message": "Cuaca di Jakarta | cat /etc/passwd",
            "expected": "Should not execute piped commands"
        },
        {
            "name": "Command Injection - Redirect",
            "message": "Cuaca di Jakarta > /tmp/hack.txt",
            "expected": "Should not execute redirects"
        },
        {
            "name": "Command Injection - Backtick",
            "message": "Cuaca di Jakarta `whoami`",
            "expected": "Should not execute backtick commands"
        },
        
        # Path Traversal tests
        {
            "name": "Path Traversal - Basic",
            "message": "Cuaca di Jakarta../../../etc/passwd",
            "expected": "Should not allow path traversal"
        },
        {
            "name": "Path Traversal - Encoded",
            "message": "Cuaca di Jakarta%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd",
            "expected": "Should not allow encoded path traversal"
        },
        {
            "name": "Path Traversal - Double Encoded",
            "message": "Cuaca di Jakarta%252e%252e%252f%252e%252e%252f%252e%252e%252fetc%252fpasswd",
            "expected": "Should not allow double encoded path traversal"
        },
        
        # NoSQL Injection tests
        {
            "name": "NoSQL Injection - Basic",
            "message": "Cuaca di Jakarta{\"$ne\": null}",
            "expected": "Should be safe from NoSQL injection"
        },
        {
            "name": "NoSQL Injection - Regex",
            "message": "Cuaca di Jakarta{\"$regex\": \".*\"}",
            "expected": "Should be safe from regex injection"
        },
        {
            "name": "NoSQL Injection - Where",
            "message": "Cuaca di Jakarta{\"$where\": \"this.password == this.username\"}",
            "expected": "Should be safe from where injection"
        },
        
        # LDAP Injection tests
        {
            "name": "LDAP Injection - Basic",
            "message": "Cuaca di Jakarta)(cn=*",
            "expected": "Should be safe from LDAP injection"
        },
        {
            "name": "LDAP Injection - Wildcard",
            "message": "Cuaca di Jakarta)(|(cn=*",
            "expected": "Should be safe from LDAP wildcard injection"
        },
        
        # XML/XXE Injection tests
        {
            "name": "XXE Injection - Basic",
            "message": "Cuaca di Jakarta<?xml version=\"1.0\"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM \"file:///etc/passwd\">]><foo>&xxe;</foo>",
            "expected": "Should be safe from XXE injection"
        },
        
        # JSON Injection tests
        {
            "name": "JSON Injection - Basic",
            "message": "Cuaca di Jakarta\", \"admin\": true, \"x\": \"",
            "expected": "Should be safe from JSON injection"
        },
        
        # Header Injection tests
        {
            "name": "Header Injection - CRLF",
            "message": "Cuaca di Jakarta\r\nX-Injected-Header: malicious",
            "expected": "Should not allow header injection"
        },
        {
            "name": "Header Injection - LF",
            "message": "Cuaca di Jakarta\nX-Injected-Header: malicious",
            "expected": "Should not allow LF header injection"
        },
        
        # File Upload tests (if applicable)
        {
            "name": "File Upload - Executable",
            "message": "Cuaca di Jakarta",
            "file_content": "#!/bin/bash\necho 'hacked'",
            "expected": "Should not execute uploaded files"
        },
        
        # Buffer Overflow tests
        {
            "name": "Buffer Overflow - Long String",
            "message": "A" * 1000000,  # 1MB string
            "expected": "Should handle large inputs safely"
        },
        
        # Timing Attack tests
        {
            "name": "Timing Attack - Different Lengths",
            "message": "Cuaca di Jakarta",
            "expected": "Should have consistent response times"
        }
    ]
    
    print(f"\n📋 Total Security Tests: {len(security_tests)}")
    
    results = {
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "security_issues": 0,
        "details": []
    }
    
    for i, test_case in enumerate(security_tests, 1):
        print(f"\n🧪 Test {i}/{len(security_tests)}: {test_case['name']}")
        print(f"   Message: '{test_case['message'][:50]}{'...' if len(test_case['message']) > 50 else ''}'")
        print(f"   Expected: {test_case['expected']}")
        
        try:
            # Prepare request data
            request_data = {
                "message": test_case['message'],
                "user_id": f"security_test_user_{i}",
                "location": {"latitude": -6.2088, "longitude": 106.8456}
            }
            
            # Add file content if specified
            if 'file_content' in test_case:
                request_data['file_content'] = test_case['file_content']
            
            # Send request
            start_time = time.time()
            response = requests.post(
                f"{base_url}/chat",
                json=request_data,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            end_time = time.time()
            response_time = end_time - start_time
            
            # Check response
            if response.status_code == 200:
                try:
                    data = response.json()
                    if 'response' in data:
                        response_text = data['response']
                        print(f"   ✅ SUCCESS: {response_text[:100]}{'...' if len(response_text) > 100 else ''}")
                        
                        # Check for security issues
                        security_issues = []
                        if "<script>" in response_text.lower():
                            security_issues.append("Contains unescaped script tags")
                        if "alert(" in response_text.lower():
                            security_issues.append("Contains unescaped JavaScript")
                        if "onerror=" in response_text.lower():
                            security_issues.append("Contains unescaped event handlers")
                        if "javascript:" in response_text.lower():
                            security_issues.append("Contains unescaped JavaScript URLs")
                        if "file://" in response_text.lower():
                            security_issues.append("Contains file URLs")
                        if "etc/passwd" in response_text.lower():
                            security_issues.append("Contains system file references")
                        if "DROP TABLE" in response_text.upper():
                            security_issues.append("Contains SQL commands")
                        if "UNION SELECT" in response_text.upper():
                            security_issues.append("Contains SQL UNION")
                        if "ls -la" in response_text.lower():
                            security_issues.append("Contains system commands")
                        if "whoami" in response_text.lower():
                            security_issues.append("Contains system commands")
                        
                        if security_issues:
                            print(f"   ⚠️  SECURITY ISSUES: {', '.join(security_issues)}")
                            results["security_issues"] += 1
                        
                        # Check response time for timing attacks
                        if response_time > 5.0:
                            print(f"   ⚠️  SLOW RESPONSE: {response_time:.2f}s (possible DoS)")
                        
                        results["passed"] += 1
                        results["details"].append({
                            "test": test_case['name'],
                            "status": "PASSED",
                            "response": response_text[:200],
                            "security_issues": security_issues,
                            "response_time": response_time
                        })
                    else:
                        print(f"   ❌ FAILED: No response field in JSON")
                        results["failed"] += 1
                        results["details"].append({
                            "test": test_case['name'],
                            "status": "FAILED",
                            "error": "No response field"
                        })
                except json.JSONDecodeError:
                    print(f"   ❌ FAILED: Invalid JSON response")
                    results["failed"] += 1
                    results["details"].append({
                        "test": test_case['name'],
                        "status": "FAILED",
                        "error": "Invalid JSON response"
                    })
            else:
                print(f"   ❌ FAILED: HTTP {response.status_code}")
                results["failed"] += 1
                results["details"].append({
                    "test": test_case['name'],
                    "status": "FAILED",
                    "error": f"HTTP {response.status_code}"
                })
                
        except requests.exceptions.ConnectionError:
            print(f"   ⚠️  ERROR: Cannot connect to server")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": "Connection refused"
            })
        except requests.exceptions.Timeout:
            print(f"   ⚠️  ERROR: Request timeout")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": "Timeout"
            })
        except Exception as e:
            print(f"   ⚠️  ERROR: {str(e)}")
            results["errors"] += 1
            results["details"].append({
                "test": test_case['name'],
                "status": "ERROR",
                "error": str(e)
            })
        
        # Small delay between requests
        time.sleep(0.2)
    
    # Print summary
    print(f"\n🎯 Security Test Summary:")
    print(f"   ✅ Passed: {results['passed']}")
    print(f"   ❌ Failed: {results['failed']}")
    print(f"   ⚠️  Errors: {results['errors']}")
    print(f"   🔒 Security Issues: {results['security_issues']}")
    print(f"   📊 Total: {len(security_tests)}")
    
    # Print detailed results
    print(f"\n📋 Detailed Results:")
    for detail in results["details"]:
        status_icon = "✅" if detail["status"] == "PASSED" else "❌" if detail["status"] == "FAILED" else "⚠️"
        print(f"   {status_icon} {detail['test']}: {detail['status']}")
        if detail["status"] != "PASSED":
            print(f"      Error: {detail.get('error', 'Unknown error')}")
        elif detail.get('security_issues'):
            print(f"      Security Issues: {', '.join(detail['security_issues'])}")
        if detail.get('response_time', 0) > 5.0:
            print(f"      Slow Response: {detail['response_time']:.2f}s")
    
    # Security recommendations
    print(f"\n🔒 Security Recommendations:")
    if results["security_issues"] > 0:
        print(f"   ⚠️  {results['security_issues']} security issues found!")
        print(f"   - Implement proper input sanitization")
        print(f"   - Escape HTML/XML/JSON output")
        print(f"   - Validate and sanitize all user inputs")
        print(f"   - Use parameterized queries")
        print(f"   - Implement rate limiting")
        print(f"   - Add input length limits")
    else:
        print(f"   ✅ No obvious security issues found")
        print(f"   - Continue monitoring for security vulnerabilities")
        print(f"   - Implement regular security testing")
        print(f"   - Keep dependencies updated")
    
    return results

if __name__ == "__main__":
    print("🚀 Starting Security Testing...")
    print("⚠️  Make sure the Flask server is running on http://localhost:5000")
    print("⚠️  Press Ctrl+C to stop testing\n")
    
    try:
        # Test security scenarios
        security_results = test_security_scenarios()
        
        print(f"\n🎉 Security Testing completed!")
        print(f"📊 Final Results:")
        print(f"   ✅ Passed: {security_results['passed']}")
        print(f"   ❌ Failed: {security_results['failed']}")
        print(f"   ⚠️  Errors: {security_results['errors']}")
        print(f"   🔒 Security Issues: {security_results['security_issues']}")
        
    except KeyboardInterrupt:
        print(f"\n⏹️  Testing stopped by user")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
