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
                
                // Delay between emails (ensure Gmail fully resets)
                if (i < recipients.length - 1) {
                    await new Promise(r => setTimeout(r, 5000));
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
        try {
            // STEP 1: Close one existing compose window (cleanup)
            const existingDiscard = document.querySelector('[aria-label*="Discard"], [aria-label*="discard"]');
            if (existingDiscard) {
                existingDiscard.click();
                await new Promise(r => setTimeout(r, 300));
            }
            
            // STEP 2: Open compose window
            const g5 = document.querySelector('[gh="cm"]');
            if (!g5) throw new Error('Compose button not found');
            g5.click();
            
            // Wait for compose to render
            await new Promise(r => setTimeout(r, 2000));
            
            console.log('  ✓ Compose opened');
            
            // STEP 3: Enter recipient email (try multiple selectors)
            let recipientField = document.querySelector('input[name="to"]');
            if (!recipientField) {
                recipientField = document.querySelector('textarea[name="to"]');
            }
            if (!recipientField) {
                recipientField = document.querySelector('[aria-label*="To"]');
            }
            if (!recipientField) {
                recipientField = document.querySelector('[name="to"]');
            }
            if (!recipientField) {
                // Try finding by role in compose dialog
                const composeDialog = document.querySelector('[role="dialog"]');
                if (composeDialog) {
                    recipientField = composeDialog.querySelector('input[type="text"]');
                }
            }
            if (!recipientField) throw new Error('Recipient field not found');
            
            recipientField.focus();
            recipientField.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            // Insert text
            document.execCommand('insertText', false, g2);
            await new Promise(r => setTimeout(r, 100));
            
            // Create recipient chip
            recipientField.dispatchEvent(new KeyboardEvent('keydown', { key: 'Tab', keyCode: 9, bubbles: true }));
            await new Promise(r => setTimeout(r, 100));
            
            console.log('  ✓ Recipient: ' + g2);
            
            // STEP 4: Enter subject
            let subjectField = document.querySelector('input[name="subjectbox"]');
            if (!subjectField) {
                subjectField = document.querySelector('[aria-label*="Subject"]');
            }
            if (!subjectField) {
                // Try finding input with placeholder or aria-label containing "Subject"
                const inputs = document.querySelectorAll('input[type="text"]');
                for (const input of inputs) {
                    const ariaLabel = input.getAttribute('aria-label') || '';
                    const placeholder = input.getAttribute('placeholder') || '';
                    const name = input.getAttribute('name') || '';
                    if (ariaLabel.toLowerCase().includes('subject') || 
                        placeholder.toLowerCase().includes('subject') ||
                        name.toLowerCase().includes('subject')) {
                        subjectField = input;
                        break;
                    }
                }
            }
            if (!subjectField) throw new Error('Subject field not found');
            
            subjectField.focus();
            subjectField.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            // Insert text
            document.execCommand('insertText', false, g3);
            await new Promise(r => setTimeout(r, 100));
            
            console.log('  ✓ Subject: ' + g3);
            
            // STEP 5: Enter body
            let bodyField = document.querySelector('[g_editable="true"]');
            if (!bodyField) {
                bodyField = document.querySelector('[role="textbox"][aria-label*="Message"]');
            }
            if (!bodyField) {
                bodyField = document.querySelector('[contenteditable="true"]');
            }
            if (!bodyField) {
                // Try finding by role=textbox with specific classes
                const textboxes = document.querySelectorAll('[role="textbox"]');
                for (const box of textboxes) {
                    const ariaLabel = box.getAttribute('aria-label') || '';
                    if (ariaLabel.toLowerCase().includes('message') || 
                        ariaLabel.toLowerCase().includes('body')) {
                        bodyField = box;
                        break;
                    }
                }
            }
            if (!bodyField) {
                // Last resort: find contenteditable div in compose dialog
                const composeDialog = document.querySelector('[role="dialog"]');
                if (composeDialog) {
                    bodyField = composeDialog.querySelector('div[contenteditable="true"]');
                }
            }
            if (!bodyField) throw new Error('Body field not found');
            
            bodyField.focus();
            bodyField.focus();
            await new Promise(r => setTimeout(r, 100));
            
            // Clear field
            document.execCommand('selectAll');
            document.execCommand('delete');
            await new Promise(r => setTimeout(r, 50));
            
            if (isHtml) {
                // DataTransfer for HTML
                const dataTransfer = new DataTransfer();
                dataTransfer.setData('text/html', g4);
                dataTransfer.setData('text/plain', g4.replace(/<[^>]*>/g, ''));
                
                const pasteEvent = new ClipboardEvent('paste', {
                    clipboardData: dataTransfer,
                    bubbles: true,
                    cancelable: true
                });
                
                bodyField.dispatchEvent(pasteEvent);
                await new Promise(r => setTimeout(r, 150));
                
                console.log('  ✓ Body: HTML');
            } else {
                // execCommand for plain text
                document.execCommand('insertText', false, g4);
                await new Promise(r => setTimeout(r, 100));
                
                console.log('  ✓ Body: Text');
            }
            
            // STEP 6: Send email with Ctrl+Enter
            console.log('  → Sending...');
            bodyField.focus();
            bodyField.focus();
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
            bodyField.dispatchEvent(sendEvent);
            
            // STEP 7: Verify send happened (compose should close)
            const composeClosed = await waitFor(
                () => !document.querySelector('[role="dialog"][aria-label*="New Message"]'),
                3000
            );
            
            if (!composeClosed) {
                throw new Error('Send failed - compose still open');
            }
            
            // STEP 8: Wait for Gmail to finish sending
            await new Promise(r => setTimeout(r, 500));
            
            await waitFor(
                () => !document.querySelector('[aria-label*="Sending"]') && 
                      !document.querySelector('[role="alert"][aria-live="assertive"]'),
                3000
            );
            
            console.log('  ✓ Sent (verified)');
            return true;
            
        } catch (error) {
            console.error('  ✗ Failed:', error.message);
            
            // Close one compose window on error
            const discardBtn = document.querySelector('[aria-label*="Discard"], [aria-label*="discard"]');
            if (discardBtn) discardBtn.click();
            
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
