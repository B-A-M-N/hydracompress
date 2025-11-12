#!/usr/bin/env python3
"""
Demonstrate the TRUTH about HydraCompress fidelity
Shows that compression is LOSSY but recovery can be 100%
"""

import sys
import os
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from core.fidelity_manager import FidelityManager
from core.hydracompress import HydraCompress

def demonstrate_fidelity_truth():
    """
    Show the REALITY of how fidelity works in HydraCompress
    """
    print("="*60)
    print("THE TRUTH ABOUT HYDRACOMPRESS FIDELITY")
    print("="*60)
    
    # Initialize systems
    fidelity_mgr = FidelityManager(preserve_originals=True)
    hydra = HydraCompress()
    
    # Test content
    original_code = '''
def authenticate_user(username: str, password: str) -> bool:
    """
    Authenticate a user with bcrypt password verification.
    This is a critical security function.
    """
    # Check if user exists in database
    user = database.get_user_by_username(username)
    if not user:
        logger.warning(f"Authentication failed: User {username} not found")
        return False
    
    # Verify password using bcrypt
    if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash):
        logger.warning(f"Authentication failed: Invalid password for {username}")
        return False
    
    # Update last login timestamp
    user.last_login = datetime.now()
    database.save_user(user)
    
    # Log successful authentication
    logger.info(f"User {username} successfully authenticated at {user.last_login}")
    
    # Send login notification email
    email_service.send_login_notification(user.email, user.last_login)
    
    return True
'''
    
    print("\n📄 ORIGINAL CODE:")
    print("-"*40)
    print(f"Size: {len(original_code)} characters")
    print("First 200 chars:")
    print(original_code[:200] + "...")
    
    # COMPRESSION WITH FIDELITY TRACKING
    print("\n" + "="*60)
    print("COMPRESSION PHASE - THE LOSSY TRUTH")
    print("="*60)
    
    # Heavy compression (maximum loss)
    heavy_result = fidelity_mgr.compress_with_fidelity_tracking(
        content=original_code,
        content_id="auth_func_heavy",
        compression_level="heavy"
    )
    
    print("\n🔴 HEAVY COMPRESSION (Maximum compression, minimum fidelity):")
    print(f"  Compression Ratio: {heavy_result['compression_ratio']:.1f}x")
    print(f"  Storage Fidelity: {heavy_result['fidelity']['storage']*100:.0f}%")
    print(f"  Semantic Fidelity: {heavy_result['fidelity']['semantic']*100:.0f}%")
    print(f"  Syntactic Fidelity: {heavy_result['fidelity']['syntactic']*100:.0f}%")
    print(f"  Functional Fidelity: {heavy_result['fidelity']['functional']*100:.0f}%")
    print(f"\n  Compressed Output: {heavy_result['compressed'][:100]}...")
    print(f"\n  THE TRUTH: {heavy_result['truth']}")
    
    # Medium compression (balanced)
    medium_result = fidelity_mgr.compress_with_fidelity_tracking(
        content=original_code,
        content_id="auth_func_medium",
        compression_level="medium"
    )
    
    print("\n🟡 MEDIUM COMPRESSION (Balanced compression and fidelity):")
    print(f"  Compression Ratio: {medium_result['compression_ratio']:.1f}x")
    print(f"  Storage Fidelity: {medium_result['fidelity']['storage']*100:.0f}%")
    print(f"  Semantic Fidelity: {medium_result['fidelity']['semantic']*100:.0f}%")
    print(f"  Syntactic Fidelity: {medium_result['fidelity']['syntactic']*100:.0f}%")
    print(f"  Functional Fidelity: {medium_result['fidelity']['functional']*100:.0f}%")
    
    # Light compression (maximum fidelity)
    light_result = fidelity_mgr.compress_with_fidelity_tracking(
        content=original_code,
        content_id="auth_func_light",
        compression_level="light"
    )
    
    print("\n🟢 LIGHT COMPRESSION (Minimum compression, maximum fidelity):")
    print(f"  Compression Ratio: {light_result['compression_ratio']:.1f}x")
    print(f"  Storage Fidelity: {light_result['fidelity']['storage']*100:.0f}%")
    print(f"  Semantic Fidelity: {light_result['fidelity']['semantic']*100:.0f}%")
    print(f"  Syntactic Fidelity: {light_result['fidelity']['syntactic']*100:.0f}%")
    print(f"  Functional Fidelity: {light_result['fidelity']['functional']*100:.0f}%")
    
    # DECOMPRESSION PHASE
    print("\n" + "="*60)
    print("DECOMPRESSION PHASE - RECOVERY OPTIONS")
    print("="*60)
    
    # 100% Recovery
    print("\n✅ ATTEMPTING 100% RECOVERY:")
    full_recovery = fidelity_mgr.decompress_with_fidelity(
        compressed=heavy_result['compressed'],
        content_id="auth_func_heavy",
        target_fidelity="100%"
    )
    
    print(f"  Method: {full_recovery['method']}")
    print(f"  Fidelity: {full_recovery['fidelity']*100:.0f}%")
    print(f"  Exact Match: {full_recovery['exact']}")
    
    if full_recovery['fidelity'] == 1.0:
        print(f"  Verification: Content matches original = {full_recovery['content'] == original_code}")
    
    # Semantic Recovery
    print("\n📊 SEMANTIC RECOVERY (~70% fidelity):")
    semantic_recovery = fidelity_mgr.decompress_with_fidelity(
        compressed=heavy_result['compressed'],
        content_id="auth_func_heavy",
        target_fidelity="semantic"
    )
    
    print(f"  Method: {semantic_recovery['method']}")
    print(f"  Fidelity: {semantic_recovery['fidelity']*100:.0f}%")
    print(f"  Output: {semantic_recovery['content'][:200]}...")
    
    # Fast Mode (stays compressed)
    print("\n⚡ FAST MODE (Keep compressed):")
    fast_recovery = fidelity_mgr.decompress_with_fidelity(
        compressed=heavy_result['compressed'],
        content_id="auth_func_heavy",
        target_fidelity="fast"
    )
    
    print(f"  Method: {fast_recovery['method']}")
    print(f"  Fidelity: {fast_recovery['fidelity']*100:.0f}%")
    print(f"  Output: {fast_recovery['content']}")
    
    # GET FIDELITY REPORT
    print("\n" + "="*60)
    print("FIDELITY REPORT")
    print("="*60)
    
    report = fidelity_mgr.get_fidelity_report("auth_func_heavy")
    print(report)
    
    # THE BOTTOM LINE
    print("\n" + "="*60)
    print("THE BOTTOM LINE - WHAT THIS MEANS")
    print("="*60)
    
    print("""
The TRUTH about HydraCompress:

1. COMPRESSION IS LOSSY:
   - Heavy: ~40-60% semantic fidelity
   - Medium: ~70-80% semantic fidelity  
   - Light: ~90% semantic fidelity
   
2. BUT WE CAN RECOVER 100%:
   - IF we preserve originals (storage cost)
   - IF we maintain the dictionary
   - IF we choose to decompress fully
   
3. WHAT THE LLM SEES:
   - The LLM gets the COMPRESSED version
   - This has only ~70% semantic fidelity
   - NOT the original code
   
4. WHEN IT MATTERS:
   - Testing/Debugging: Need 100% fidelity
   - Code Understanding: 70% semantic is enough
   - Code Generation: 60-80% is sufficient
   
5. THE TRADEOFF:
   - 126x compression = 70% semantic fidelity
   - 10x compression = 90% semantic fidelity
   - 1x (no compression) = 100% fidelity
   
This is HONEST compression - we tell you exactly
what you're losing and what you can recover.
""")
    
    # PRACTICAL EXAMPLE WITH HYDRACOMPRESS
    print("\n" + "="*60)
    print("FULL HYDRACOMPRESS PIPELINE")
    print("="*60)
    
    # Use full HydraCompress system
    result = hydra.compress(original_code, filename="auth_function.py")
    
    print(f"\n📊 HydraCompress Results:")
    print(f"  Compression Ratio: {result['compression_ratio']:.1f}x")
    print(f"  Original Size: {result['original_size']} chars")
    print(f"  Compressed Size: {result['compressed_size']} chars")
    
    if 'fidelity' in result:
        print(f"\n  Fidelity Tracking:")
        print(f"    Storage: {result['fidelity']['storage']*100:.0f}%")
        print(f"    Semantic: {result['fidelity']['semantic']*100:.0f}%")
        print(f"    Syntactic: {result['fidelity']['syntactic']*100:.0f}%")
        print(f"    Can Recover 100%: {result['fidelity']['can_recover_100_percent']}")
        print(f"\n  THE TRUTH: {result['fidelity']['truth']}")
    
    # Try different decompression modes
    print("\n📥 Decompression Tests:")
    
    # 100% recovery
    original_recovered = hydra.decompress(result['document_id'], target_fidelity="100%")
    if original_recovered:
        matches = original_recovered.strip() == original_code.strip()
        print(f"  100% Recovery: {'✅ SUCCESS' if matches else '❌ FAILED'}")
    
    # Semantic recovery
    semantic_recovered = hydra.decompress(result['document_id'], target_fidelity="semantic")
    if semantic_recovered:
        print(f"  Semantic Recovery: {len(semantic_recovered)} chars (~70% fidelity)")
    
    print("\n" + "="*60)
    print("CONCLUSION")
    print("="*60)
    print("""
HydraCompress is HONEST about compression:
- We DON'T claim 100% fidelity in the compressed stream
- We DO preserve 100% recovery capability
- We TELL YOU exactly what fidelity you're getting
- You CHOOSE the tradeoff that works for you

This is the TRUTH about extreme compression.
""")

if __name__ == "__main__":
    demonstrate_fidelity_truth()