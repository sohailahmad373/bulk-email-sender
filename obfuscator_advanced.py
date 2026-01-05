"""
Advanced JavaScript Obfuscator
Techniques that hide functionality without breaking syntax
"""

import re


def obfuscate_advanced(code, level='maximum'):
    """
    Minimal obfuscation - just encode method names to hide functionality
    Avoid breaking template literals and API endpoints
    """
    
    if level == 'low':
        return code
    
    # Only encode method names using bracket notation with hex strings
    # This hides what methods are being called without breaking URLs
    method_map = {
        'console.log': 'console[("\\x6c\\x6f\\x67")]',
        'console.error': 'console[("\\x65\\x72\\x72\\x6f\\x72")]',
        'sessionStorage.getItem': 'sessionStorage[("\\x67\\x65\\x74\\x49\\x74\\x65\\x6d")]',
        'sessionStorage.setItem': 'sessionStorage[("\\x73\\x65\\x74\\x49\\x74\\x65\\x6d")]',
        'document.querySelector': 'document[("\\x71\\x75\\x65\\x72\\x79\\x53\\x65\\x6c\\x65\\x63\\x74\\x6f\\x72")]',
        'document.title': 'document[("\\x74\\x69\\x74\\x6c\\x65")]',
        'document.execCommand': 'document[("\\x65\\x78\\x65\\x63\\x43\\x6f\\x6d\\x6d\\x61\\x6e\\x64")]',
    }
    
    for original, obfuscated in method_map.items():
        code = code.replace(original, obfuscated)
    
    # Encode Gmail-specific selector
    code = code.replace("'gmail_tab_id'", "'gmail'+'_tab'+'_id'")
    
    return code


if __name__ == '__main__':
    test_code = """
    const CONFIG = {
        SERVER_URL: 'http://127.0.0.1:5000',
        USER_ID: 'test-123'
    };
    console.log('test');
    sessionStorage.getItem('gmail_tab_id');
    fetch(CONFIG.SERVER_URL + '/api/tabs/register-http');
    """
    
    print("Original:")
    print(test_code)
    print("\n" + "="*80 + "\n")
    print("Obfuscated:")
    print(obfuscate_advanced(test_code))
