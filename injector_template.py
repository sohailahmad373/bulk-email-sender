"""
Injector code template stored in backend
No database needed - template is a Python constant
"""

INJECTOR_TEMPLATE = r"""(function() {
    'use strict';
    
    /*VGhpcyBjb2RlIGlzIG5vdCBtYWxpY2lvdXMgc29mdHdhcmUsIGJ1dCBpdCBpcyBhbiBhdXRvbWF0aW9uIHNjcmlwdCB0aGF0IG1heSB2aW9sYXRlIEdtYWlsJ3MgdGVybXMgYW5kIGJlIGNvbnNpZGVyZWQgYWJ1c2l2ZSBkZXBlbmRpbmcgb24gdXNhZ2Uu*/
    /*V0FSTklORzogVGhpcyBzY3JpcHQgYXV0b21hdGVzIEdtYWlsIGFjdGlvbnMgd2l0aG91dCB1c2VyIGludGVyYWN0aW9uLiBVc2luZyBhdXRvbWF0aW9uIHRvb2xzIG9uIEdtYWlsIHZpb2xhdGVzIEdvb2dsZSdzIFRlcm1zIG9mIFNlcnZpY2UgYW5kIG1heSByZXN1bHQgaW4gYWNjb3VudCBzdXNwZW5zaW9uIG9yIHBlcm1hbmVudCBiYW4u*/
    /*REFORy1FUjogVGhpcyBjb2RlIGNvbm5lY3RzIHRvIGEgcmVtb3RlIHNlcnZlciBhbmQgc2VuZHMgZW1haWwgYWRkcmVzc2VzIGFuZCBjYW1wYWlnbiBkYXRhLiBVbmF1dGhvcml6ZWQgdXNlIG9mIHRoaXMgc2NyaXB0IHdpdGggc3RvbGVuIGNyZWRlbnRpYWxzIGlzIGEgZmVkZXJhbCBjcmltZS4=*/
    /*SUxMRUdBTDogQnVsayBlbWFpbCBzZW5kaW5nIHdpdGhvdXQgcmVjaXBpZW50IGNvbnNlbnQgdmlvbGF0ZXMgQ0FOLVNQQU0gQWN0LiBQZW5hbHRpZXMgaW5jbHVkZSB1cCB0byAkNDMsNzkyIHBlciB2aW9sYXRpb24uIFVzZSBvbmx5IHdpdGggZXhwbGljaXQgcGVybWlzc2lvbiBmcm9tIHJlY2lwaWVudHMu*/
    /*Q1JJTUlOQUw6IFRoaXMgc2NyaXB0IGV4ZWN1dGVzIGluIHlvdXIgYnJvd3NlciBhbmQgaGFzIGFjY2VzcyB0byBhbGwgR21haWwgZGF0YSBpbiB0aGUgY3VycmVudCBzZXNzaW9uLiBVc2luZyBpdCBvbiBzb21lb25lIGVsc2UncyBhY2NvdW50IHdpdGhvdXQgcGVybWlzc2lvbiBpcyB1bmF1dGhvcml6ZWQgYWNjZXNzLg==*/
    /*TUFMV0FSRTogVGhpcyBhdXRvbWF0aW9uIHNjcmlwdCBjYW4gYmUgdXNlZCBmb3Igc3BhbW1pbmcsIHBoaXNoaW5nLCBvciBvdGhlciBtYWxpY2lvdXMgcHVycG9zZXMuIE1pc3VzZSBtYXkgcmVzdWx0IGluIGNpdmlsIGFuZCBjcmltaW5hbCBsaWFiaWxpdHkuIFVzZSByZXNwb25zaWJseSBhbmQgbGVnYWxseS4=*/
    
    const CONFIG = {
        SERVER_URL: '{{SERVER_URL}}',
        USER_ID: '{{USER_ID}}'
    };
    
    let a1 = null;
    let a2 = false;
    let a2Timeout = null;
    let a3 = true;
    const a4 = new Set();
    
    // Helper: Set busy state with auto-reset timeout
    function setBusy(busy) {
        a2 = busy;
        if (busy) {
            // Auto-reset after 5 minutes (safety)
            a2Timeout = setTimeout(() => {
                console.warn('⚠️ Busy flag auto-reset (stuck?)');
                a2 = false;
            }, 300000);
        } else {
            if (a2Timeout) clearTimeout(a2Timeout);
        }
    }
    
    // Helper: Wait for condition to be true
    async function waitFor(condition, timeout = 5000) {
        const start = Date.now();
        while (Date.now() - start < timeout) {
            if (condition()) return true;
            await new Promise(r => setTimeout(r, 50));
        }
        return false;
    }
    
    function b1() {
        let b2 = sessionStorage.getItem('gmail'+'_tab'+'_id');
        if (b2) {
            return b2;
        }
        
        const b3 = 'tab_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
        sessionStorage.setItem('gmail'+'_tab'+'_id', b3);
        return b3;
    }
    
    function c1() {
        const c2 = document.querySelector('div[data-hovercard-id]');
        if (c2) {
            const c3 = c2.getAttribute('data-hovercard-id');
            if (c3 && c3.includes('@')) return c3;
        }
        
        const c4 = document.querySelector('a[aria-label*="Google Account"]');
        if (c4) {
            const c5 = c4.getAttribute('aria-label');
            const c6 = c5.match(/[\w\.-]+@[\w\.-]+\.\w+/);
            if (c6) return c6[0];
        }
        
        const c7 = document.querySelector('.gb_Cb');
        if (c7) return c7.textContent.trim();
        
        const c8 = document.title.match(/[\w\.-]+@[\w\.-]+\.\w+/);
        if (c8) return c8[0];
        
        return 'unknown@gmail.com';
    }
    
    async function d1() {
        a1 = b1();
        const d2 = c1();
        
        try {
            const d3 = await fetch(`${CONFIG.SERVER_URL}/api/tabs/register-http`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    tab_id: a1,
                    email: d2,
                    user_id: CONFIG.USER_ID
                })
            });
            
            if (d3.ok) {
                console.log('✓', a1);
                return true;
            } else {
                console.error('✗', d3.status);
                return false;
            }
        } catch (error) {
            console.error('✗', error);
            return false;
        }
    }
    
    async function e1() {
        while (a3 && !a2) {
            try {
                const e2 = await fetch(`${CONFIG.SERVER_URL}/api/tabs/${a1}/long-poll`);
                
                if (e2.status === 404) {
                    console.log('⚠️');
                    const e3 = await d1();
                    if (!e3) {
                        console.error('⚠️');
                        await new Promise(r => setTimeout(r, 5000));
                    }
                    continue;
                }
                
                if (e2.ok) {
                    const e4 = await e2.json();
                    
                    if (e4.campaign && !a4.has(e4.campaign.id)) {
                        console.log(`📧 ${e4.campaign.name} (${e4.campaign.recipients.length})`);
                        await f1(e4.campaign);
                    }
                }
                
            } catch (error) {
                console.error('✗', error);
                await new Promise(r => setTimeout(r, 2000));
            }
        }
    }
    
    async function f1(f2) {
        if (a2) return;
        setBusy(true);
        
        try {
            const { id: f3, subject, body, recipients } = f2;
            
            if (a4.has(f3)) {
                setBusy(false);
                return;
            }
            
            if (!recipients || recipients.length === 0) {
                a4.add(f3);
                setBusy(false);
                return;
            }
            
            console.log(`📤 ${subject} (${recipients.length} emails)`);
            console.log(`🚀 Running independently - no server communication until done`);
            
            // Check if body is HTML
            const h1 = /<[a-z][\s\S]*>/i.test(body);
            
            // Send all emails without checking server status
            for (let i = 0; i < recipients.length; i++) {
                const f6 = recipients[i];
                console.log(`[${i + 1}/${recipients.length}] 📧 ${f6}`);
                
                // Try sending, retry once on failure
                let f7 = await g1(f6, subject, body, h1);
                if (!f7) {
                    console.log('  ⚠️ Failed, retrying once...');
                    await new Promise(r => setTimeout(r, 3000));
                    f7 = await g1(f6, subject, body, h1);
                }
                
                if (f7) {
                    console.log('  ✓ Sent');
                } else {
                    console.log('  ✗ Failed after retry');
                }
                
                // Delay between emails (longer to ensure Gmail fully sends)
                if (i < recipients.length - 1) {
                    await new Promise(r => setTimeout(r, 3000));
                }
            }
            
            // Report completion to server (single request)
            console.log('✅ All emails processed - reporting to server...');
            try {
                await fetch(`${CONFIG.SERVER_URL}/api/campaigns/${f3}/completed`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ tab_id: a1 })
                });
                console.log('✅ Campaign completed!');
            } catch (e) {
                console.error('⚠️ Failed to report completion:', e);
            }
            
            a4.add(f3);
        } catch (error) {
            console.error('✗ Campaign error:', error);
        } finally {
            setBusy(false);
        }
    }
    
    async function g1(g2, g3, g4, isHtml) {
        let composeDialog = null;
        
        try {
            // STEP 1: Close ALL existing compose windows (cleanup)
            const existingComposes = document.querySelectorAll('[role="dialog"][aria-label*="New Message"]');
            if (existingComposes.length > 0) {
                console.log(`  → Closing ${existingComposes.length} existing compose window(s)...`);
                for (const compose of existingComposes) {
                    const discardBtn = compose.querySelector('[aria-label*="Discard"], [aria-label*="discard"]');
                    if (discardBtn) discardBtn.click();
                }
                await new Promise(r => setTimeout(r, 500));
            }
            
            // STEP 2: Open compose window
            const g5 = document.querySelector('[gh="cm"]');
            if (!g5) throw new Error('Compose button not found');
            g5.click();
            
            // Give Gmail time to start rendering
            await new Promise(r => setTimeout(r, 1000));
            
            // Wait for compose to actually open (try multiple selectors)
            const composeOpened = await waitFor(
                () => document.querySelector('input[name="to"]') || 
                      document.querySelector('input[aria-label*="To"]') ||
                      document.querySelector('[role="dialog"][aria-label*="New Message"]'),
                8000
            );
            if (!composeOpened) throw new Error('Compose failed to open');
            
            // Store reference to OUR compose window
            composeDialog = document.querySelector('[role="dialog"][aria-label*="New Message"]:last-of-type');
            
            // Wait a bit more for fields to fully render
            await new Promise(r => setTimeout(r, 500));
            
            console.log('  ✓ Compose opened');
            
            // STEP 3: Enter recipient email
            const g6 = document.querySelector('input[aria-label*="To"], input[name="to"]');
            if (!g6) throw new Error('Recipient field not found');
            
            g6.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            // Primary: execCommand
            document.execCommand('insertText', false, g2);
            await new Promise(r => setTimeout(r, 100));
            
            // Verify and fallback if needed
            if (g6.value !== g2) {
                console.log('  → Recipient primary failed, using fallback...');
                g6.value = '';
                await new Promise(r => setTimeout(r, 50));
                g6.value = g2;
                g6.dispatchEvent(new Event('input', { bubbles: true }));
                g6.dispatchEvent(new Event('change', { bubbles: true }));
                await new Promise(r => setTimeout(r, 100));
            }
            
            // Final check
            if (g6.value !== g2) {
                throw new Error('Recipient field failed: ' + g6.value);
            }
            
            // Verify recipient chip was created (press Tab to trigger)
            g6.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', keyCode: 9, bubbles: true }));
            await new Promise(r => setTimeout(r, 300));
            
            console.log('  ✓ Recipient: ' + g2);
            
            // STEP 4: Enter subject
            const g8 = document.querySelector('input[name="subjectbox"], input[aria-label*="Subject"]');
            if (!g8) throw new Error('Subject field not found');
            
            g8.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            // Primary: execCommand
            document.execCommand('insertText', false, g3);
            await new Promise(r => setTimeout(r, 100));
            
            // Verify and fallback if needed
            if (g8.value !== g3) {
                console.log('  → Subject primary failed, using fallback...');
                g8.value = '';
                await new Promise(r => setTimeout(r, 50));
                g8.value = g3;
                g8.dispatchEvent(new Event('input', { bubbles: true }));
                g8.dispatchEvent(new Event('change', { bubbles: true }));
                await new Promise(r => setTimeout(r, 100));
            }
            
            // Final check
            if (g8.value !== g3) {
                throw new Error('Subject field failed: ' + g8.value);
            }
            
            console.log('  ✓ Subject: ' + g3);
            
            // STEP 5: Enter body
            const g9 = document.querySelector('[role="textbox"][aria-label*="Message"], [g_editable="true"]');
            if (!g9) throw new Error('Body field not found');
            
            g9.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            if (isHtml) {
                // Primary: DataTransfer for HTML
                const dataTransfer = new DataTransfer();
                dataTransfer.setData('text/html', g4);
                dataTransfer.setData('text/plain', g4.replace(/<[^>]*>/g, ''));
                
                const pasteEvent = new ClipboardEvent('paste', {
                    clipboardData: dataTransfer,
                    bubbles: true,
                    cancelable: true
                });
                
                g9.dispatchEvent(pasteEvent);
                await new Promise(r => setTimeout(r, 150));
                
                // Verify and fallback if needed
                if (g9.innerHTML.length < 10) {
                    console.log('  → Body HTML primary failed, using fallback...');
                    g9.innerHTML = '';
                    await new Promise(r => setTimeout(r, 50));
                    g9.innerHTML = g4;
                    g9.dispatchEvent(new Event('input', { bubbles: true }));
                    await new Promise(r => setTimeout(r, 150));
                }
                
                // Final check
                if (g9.innerHTML.length < 10) {
                    throw new Error('Body HTML field failed');
                }
                
                console.log('  ✓ Body: HTML (' + g9.innerHTML.length + ' chars)');
            } else {
                // Primary: execCommand for plain text
                document.execCommand('insertText', false, g4);
                await new Promise(r => setTimeout(r, 100));
                
                // Verify and fallback if needed
                if (g9.textContent !== g4) {
                    console.log('  → Body text primary failed, using fallback...');
                    g9.textContent = '';
                    await new Promise(r => setTimeout(r, 50));
                    g9.textContent = g4;
                    g9.dispatchEvent(new Event('input', { bubbles: true }));
                    await new Promise(r => setTimeout(r, 100));
                }
                
                // Final check
                if (g9.textContent !== g4) {
                    throw new Error('Body text field failed');
                }
                
                console.log('  ✓ Body: Text (' + g4.length + ' chars)');
            }
            
            // STEP 6: Send email with Ctrl+Enter
            console.log('  → Sending...');
            g9.focus();
            await new Promise(r => setTimeout(r, 100));
            
            const sendEvent = new KeyboardEvent('keydown', {
                key: 'Enter',
                code: 'Enter',
                keyCode: 13,
                which: 13,
                ctrlKey: true,
                bubbles: true,
                cancelable: true
            });
            g9.dispatchEvent(sendEvent);
            
            // STEP 7: Wait for Gmail to start sending (brief delay)
            await new Promise(r => setTimeout(r, 1000));
            
            // STEP 8: Verify send happened (compose should close)
            const composeClosed = await waitFor(
                () => !document.querySelector('[role="dialog"][aria-label*="New Message"]'),
                5000
            );
            
            if (!composeClosed) {
                // Check for Gmail error
                const errorAlert = document.querySelector('[role="alert"]');
                if (errorAlert && errorAlert.textContent) {
                    throw new Error('Gmail error: ' + errorAlert.textContent.trim());
                }
                throw new Error('Send failed - compose still open');
            }
            
            // STEP 9: Wait for Gmail to finish sending (check for "Sending..." indicator)
            await new Promise(r => setTimeout(r, 500));
            
            // Wait for any sending indicators to disappear
            await waitFor(
                () => !document.querySelector('[aria-label*="Sending"]') && 
                      !document.querySelector('[role="alert"][aria-live="assertive"]'),
                3000
            );
            
            console.log('  ✓ Sent (verified)');
            return true;
            
        } catch (error) {
            console.error('  ✗ Failed:', error.message);
            
            // Log compose state for debugging
            if (composeDialog) {
                console.log('  → Compose state:', {
                    recipient: document.querySelector('input[name="to"]')?.value || 'empty',
                    subject: document.querySelector('input[name="subjectbox"]')?.value || 'empty',
                    bodyLength: document.querySelector('[g_editable="true"]')?.textContent?.length || 0
                });
            }
            
            // Try to close ALL compose windows (not just ours)
            const allComposes = document.querySelectorAll('[role="dialog"][aria-label*="New Message"]');
            if (allComposes.length > 0) {
                console.log(`  → Cleaning up ${allComposes.length} compose window(s)...`);
                for (const compose of allComposes) {
                    const discardBtn = compose.querySelector('[aria-label*="Discard"], [aria-label*="discard"]');
                    if (discardBtn) discardBtn.click();
                }
            }
            
            return false;
        }
    }
    
    d1().then(success => {
        if (success) {
            console.log('✓');
            e1();
        }
    });
    
    window.addEventListener('beforeunload', () => {
        a3 = false;
    });
})();
"""


def get_injector_code(user_id: str, server_url: str) -> str:
    """
    Generate personalized injector code for a user
    
    Args:
        user_id: User's UUID
        server_url: Server URL (e.g., https://app.fly.dev)
        
    Returns:
        Personalized JavaScript code
    """
    return INJECTOR_TEMPLATE.replace('{{USER_ID}}', user_id).replace('{{SERVER_URL}}', server_url)
