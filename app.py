import streamlit as st
import os
import time
from PIL import Image

# Import the existing text classification pipeline
try:
    from inference.predict import classify
    HAS_TEXT_MODEL = True
except ImportError:
    HAS_TEXT_MODEL = False

# Import the new deepfake detector
try:
    from deepfake_detector import DeepfakeDetector
    detector = DeepfakeDetector()
    HAS_IMAGE_MODEL = True
except ImportError:
    HAS_IMAGE_MODEL = False

# --- UI Configuration ---
st.set_page_config(
    page_title="SafeZone AI Studio",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS for a sleek look
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E88E5;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #555;
        margin-bottom: 30px;
    }
    .safe-text {
        color: #2E7D32;
        font-weight: bold;
        padding: 10px;
        background-color: #E8F5E9;
        border-radius: 5px;
        border-left: 5px solid #2E7D32;
    }
    .unsafe-text {
        color: #C62828;
        font-weight: bold;
        padding: 10px;
        background-color: #FFEBEE;
        border-radius: 5px;
        border-left: 5px solid #C62828;
    }
    .stButton>button {
        width: 100%;
        border-radius: 20px;
        height: 50px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown('<div class="main-header">🛡️ SafeZone AI Studio</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Advanced Text Harassment & Deepfake Image Detection</div>', unsafe_allow_html=True)

# --- Tabs ---
tab1, tab2 = st.tabs(["📝 Text Analysis (Harassment/Bullying)", "🖼️ Image Analysis (Deepfakes)"])

# ====== TAB 1: TEXT HARASSMENT ======
with tab1:
    st.markdown("### Detect toxic, abusive, or harassing messaging")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        user_text = st.text_area("Enter a message to analyze:", height=150, placeholder="Type something here...")
        analyze_btn = st.button("Analyze Text", type="primary")
        
    with col2:
        st.markdown("#### Real-time Results")
        if not HAS_TEXT_MODEL:
            st.warning("⚠️ Text model (`inference.predict`) not found.")
        elif analyze_btn and user_text:
            with st.spinner("Analyzing text patterns..."):
                time.sleep(0.5) # Small artificial delay for visual effect
                label, prob = classify(user_text)
                
                # Try to map 'Unsafe/Safe' from the existing model to UI friendly terms
                is_harassment = label.lower() == 'unsafe' or str(label) == '1'
                confidence = prob * 100 if prob <= 1.0 else prob
                
                if is_harassment:
                    st.markdown(f'<div class="unsafe-text">🚨 Harassment / Unsafe<br>Confidence: {confidence:.2f}%</div>', unsafe_allow_html=True)
                    st.error("This message exhibits signs of harassment, bullying, or abusive behavior.")
                else:
                    st.markdown(f'<div class="safe-text">✅ Safe / Friendly<br>Confidence: {confidence:.2f}%</div>', unsafe_allow_html=True)
                    st.success("No harassment detected. This message appears safe.")
        elif analyze_btn and not user_text:
            st.info("Please enter some text to analyze.")


# ====== TAB 2: DEEPFAKE DETECTION ======
with tab2:
    st.markdown("### Detect AI-Generated Images & Facial Manipulations")
    
    col3, col4 = st.columns([1, 1])
    
    with col3:
        st.markdown("#### Upload an Image")
        uploaded_file = st.file_uploader("Choose an image (JPG, PNG)", type=["jpg", "jpeg", "png"])
        
        if uploaded_file is not None:
            # Display the uploaded image
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)
            
            # Save the uploaded file temporarily so the backend script can read it
            temp_path = f"temp_upload_{uploaded_file.name}"
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
                
    with col4:
        st.markdown("#### Real-time Results")
        
        if not HAS_IMAGE_MODEL:
            st.warning("⚠️ Deepfake detector model not found.")
        elif uploaded_file is not None:
            scan_btn = st.button("Scan Image for Deepfakes", type="primary", key="scan_btn")
            
            if scan_btn:
                with st.spinner("Running CNN Edge Artifact Analysis..."):
                    # Call our backend detector
                    result_string = detector.predict(temp_path)
                    
                    if "DEEPFAKE DETECTED" in result_string:
                        try:
                            conf = result_string.split("Confidence:")[1].replace("%)", "").strip()
                            st.markdown(f'<div class="unsafe-text">🤖 AI Generated / Deepfake<br>Confidence: {conf}%</div>', unsafe_allow_html=True)
                            st.error("Neural anomalies detected. This image is likely AI-generated or manipulated.")
                        except:
                            st.error(result_string)
                    elif "REAL IMAGE" in result_string:
                        try:
                            conf = result_string.split("Confidence:")[1].replace("%)", "").strip()
                            st.markdown(f'<div class="safe-text">📸 Authentic Image<br>Confidence: {conf}%</div>', unsafe_allow_html=True)
                            st.success("No anomalies detected. This appears to be an authentic photograph.")
                        except:
                            st.success(result_string)
                    else:
                        st.info(result_string)
                
                # Clean up temp file
                try:
                    os.remove(temp_path)
                except:
                    pass

    # ====== IMAGE VERIFICATION SECTION ======
    st.markdown("---")
    st.markdown("### 🔍 Image Verification")
    st.markdown("Upload an image below to verify its authenticity. Compare results with the scan above to cross-check multiple images.")

    verify_col1, verify_col2 = st.columns([1, 1])

    with verify_col1:
        st.markdown("#### Upload Image for Verification")
        verify_file = st.file_uploader(
            "Choose an image to verify (JPG, PNG)",
            type=["jpg", "jpeg", "png"],
            key="verify_uploader"
        )

        if verify_file is not None:
            verify_image = Image.open(verify_file)
            st.image(verify_image, caption="Verification Image", use_container_width=True)

            # Save temporarily
            verify_temp_path = f"temp_verify_{verify_file.name}"
            with open(verify_temp_path, "wb") as f:
                f.write(verify_file.getbuffer())

    with verify_col2:
        st.markdown("#### Verification Results")

        if not HAS_IMAGE_MODEL:
            st.warning("⚠️ Deepfake detector model not found.")
        elif verify_file is not None:
            verify_btn = st.button("Verify Image Authenticity", type="primary", key="verify_btn")

            if verify_btn:
                with st.spinner("Verifying image authenticity..."):
                    verify_result = detector.predict(verify_temp_path)

                    if "DEEPFAKE DETECTED" in verify_result:
                        try:
                            conf = verify_result.split("Confidence:")[1].replace("%)", "").strip()
                            st.markdown(
                                f'<div class="unsafe-text">🚨 Verification Failed — Likely Manipulated<br>Confidence: {conf}%</div>',
                                unsafe_allow_html=True
                            )
                            st.error("This image failed verification. Signs of AI manipulation or deepfake artifacts were detected.")
                        except:
                            st.error(verify_result)
                    elif "REAL IMAGE" in verify_result:
                        try:
                            conf = verify_result.split("Confidence:")[1].replace("%)", "").strip()
                            st.markdown(
                                f'<div class="safe-text">✅ Verification Passed — Authentic<br>Confidence: {conf}%</div>',
                                unsafe_allow_html=True
                            )
                            st.success("This image passed verification. It appears to be an authentic, unmanipulated photograph.")
                        except:
                            st.success(verify_result)
                    else:
                        st.info(verify_result)

                # Clean up temp file
                try:
                    os.remove(verify_temp_path)
                except:
                    pass

# --- Footer ---
st.markdown("---")
st.markdown("<div style='text-align: center; color: #888;'>Powered by Custom AI Models • Built with Streamlit</div>", unsafe_allow_html=True)
