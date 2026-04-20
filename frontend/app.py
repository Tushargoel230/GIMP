"""Streamlit research dashboard for GMIP."""

import streamlit as st
import requests
import pandas as pd
import json
from typing import Dict, List, Optional

# Page configuration
st.set_page_config(
    page_title="GMIP - Mutation Intelligence Platform",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Styling
st.markdown("""
<style>
    .main-header { font-size: 3rem; color: #1f77b4; font-weight: bold; }
    .sub-header { font-size: 1.5rem; color: #555; }
    .success-box { background-color: #d4edda; padding: 10px; border-radius: 5px; }
    .warning-box { background-color: #fff3cd; padding: 10px; border-radius: 5px; }
    .error-box { background-color: #f8d7da; padding: 10px; border-radius: 5px; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "api_url" not in st.session_state:
    st.session_state.api_url = "http://localhost:8000"

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# Sidebar configuration
with st.sidebar:
    st.title("⚙️ Settings")
    
    st.session_state.api_url = st.text_input(
        "API URL",
        st.session_state.api_url,
        help="GMIP API endpoint"
    )
    
    st.markdown("---")
    st.markdown("## System Status")
    
    try:
        resp = requests.get(f"{st.session_state.api_url}/health", timeout=5)
        if resp.status_code == 200:
            st.success("✅ API Connected")
            metrics = requests.get(f"{st.session_state.api_url}/metrics", timeout=5).json()
            st.metric("Total Queries", int(metrics["total_queries"]))
            st.metric("Avg Latency", f"{metrics['avg_latency_ms']:.1f}ms")
        else:
            st.error("❌ API Error")
    except:
        st.error("❌ API Unreachable")


# Main tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🔬 Single Analysis",
    "📊 Batch Analysis",
    "📈 Research Dashboard",
    "📋 Feedback & Monitoring",
    "ℹ️ Documentation"
])


# ===== TAB 1: Single Analysis =====
with tab1:
    st.markdown("## Single Mutation Analysis")
    st.write("Analyze a single mutation with comprehensive pathogenicity prediction and interpretation.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        mutation_input = st.text_input(
            "Enter Mutation",
            placeholder="e.g., BRCA1_A123T",
            help="Format: GENE_AMINO_ACID_POSITION_AMINO_ACID"
        )
    
    with col2:
        include_experiments = st.checkbox("Include Experiment Simulation", value=True)
    
    if st.button("🔬 Analyze", use_container_width=True):
        if mutation_input:
            try:
                with st.spinner("Analyzing mutation..."):
                    resp = requests.post(
                        f"{st.session_state.api_url}/full-analysis",
                        json={"mutation": mutation_input},
                        timeout=30
                    )
                
                if resp.status_code == 200:
                    result = resp.json()
                    st.session_state.last_result = result
                    
                    # Display results
                    st.success("✅ Analysis Complete")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric(
                            "Pathogenicity",
                            f"{result['prediction']['pathogenicity']:.2f}",
                            delta="+0.05" if result['prediction']['pathogenicity'] > 0.7 else "-0.05"
                        )
                    with col2:
                        st.metric("Composite Score", f"{result['prediction']['composite_score']:.2f}")
                    with col3:
                        st.metric("Confidence", f"{result['prediction']['confidence']:.1%}")
                    with col4:
                        st.metric("Gene", result['gene'])
                    
                    # Diseases
                    st.markdown("### 🏥 Associated Diseases")
                    if result.get("diseases"):
                        for disease in result["diseases"]:
                            st.write(f"• **{disease['disease']}** (confidence: {disease['confidence']:.1%})")
                    
                    # Explanation
                    st.markdown("### 💡 Interpretation")
                    exp = result['explanation']
                    st.write(f"**{exp['prediction_summary']}**")
                    st.write(exp['explanation'])
                    
                    # Non-coding analysis
                    if result.get("noncoding"):
                        st.markdown("### 🔗 Non-Coding Analysis")
                        nc = result["noncoding"]
                        st.write(f"Regulatory Type: **{nc['regulatory_type']}**")
                        st.write(f"Non-Coding Pathogenicity: {nc['noncoding_pathogenicity']:.2f}")
                    
                    # Experiments
                    if result.get("experiments"):
                        st.markdown("### 🧪 Experiment Simulation")
                        exp = result["experiments"]
                        st.write(f"Hypothesis: {exp['hypothesis']}")
                        st.write(f"Experiment Type: **{exp['experiment_type']}**")
                        st.write(f"Timeline: {exp['timeline_weeks']} weeks")
                        st.write(f"Estimated Cost: ${exp['estimated_cost_usd']:,.0f}")
                    
                    # Feedback section
                    st.markdown("### 📝 Provide Feedback")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("✅ Correct Prediction"):
                            fb_resp = requests.post(
                                f"{st.session_state.api_url}/feedback",
                                json={
                                    "mutation": mutation_input,
                                    "is_correct": True,
                                    "notes": "User confirmed correct"
                                },
                                timeout=10
                            )
                            if fb_resp.status_code == 200:
                                st.success("Feedback submitted!")
                    
                    with col2:
                        if st.button("❌ Incorrect Prediction"):
                            fb_resp = requests.post(
                                f"{st.session_state.api_url}/feedback",
                                json={
                                    "mutation": mutation_input,
                                    "is_correct": False,
                                    "notes": "User marked as incorrect"
                                },
                                timeout=10
                            )
                            if fb_resp.status_code == 200:
                                st.success("Feedback submitted!")
                
                else:
                    st.error(f"API Error: {resp.json().get('error', 'Unknown error')}")
            
            except requests.exceptions.Timeout:
                st.error("Request timeout - API took too long to respond")
            except Exception as e:
                st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a mutation")


# ===== TAB 2: Batch Analysis =====
with tab2:
    st.markdown("## Batch Mutation Analysis")
    st.write("Analyze multiple mutations and get prioritized rankings.")
    
    batch_input = st.text_area(
        "Enter Mutations (one per line)",
        placeholder="BRCA1_A123T\nTP53_R248Q\nEGFR_L858R",
        height=150
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        include_prioritization = st.checkbox("Prioritize Results", value=True)
    with col2:
        include_experiments = st.checkbox("Include Experiments", value=False)
    with col3:
        export_format = st.selectbox("Export Format", ["JSON", "CSV"])
    
    if st.button("📊 Analyze Batch", use_container_width=True):
        if batch_input:
            mutations = [m.strip() for m in batch_input.split("\n") if m.strip()]
            
            try:
                with st.spinner(f"Analyzing {len(mutations)} mutations..."):
                    resp = requests.post(
                        f"{st.session_state.api_url}/research-analysis",
                        json={
                            "mutations": mutations,
                            "include_prioritization": include_prioritization,
                            "include_experiments": include_experiments
                        },
                        timeout=60
                    )
                
                if resp.status_code == 200:
                    result = resp.json()
                    
                    st.success(f"✅ Analyzed {result['summary']['valid']} mutations")
                    
                    # Summary
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Valid", result['summary']['valid'])
                    with col2:
                        st.metric("Errors", result['summary']['errors'])
                    with col3:
                        st.metric("Processing Time", f"{result['summary']['processing_time_ms']:.0f}ms")
                    
                    # Prioritization results
                    if include_prioritization and result.get("prioritization"):
                        st.markdown("### Prioritized Mutations")
                        ranked = result["prioritization"]["ranked_mutations"]
                        
                        df_data = [
                            {
                                "Rank": m["rank"],
                                "Mutation": m["mutation"],
                                "Score": f"{m['composite_score']:.2f}",
                                "Confidence": f"{m['confidence']:.1%}"
                            }
                            for m in ranked
                        ]
                        st.dataframe(pd.DataFrame(df_data), use_container_width=True)
                    
                    # Export
                    if st.button("📥 Export Results"):
                        if export_format == "JSON":
                            st.download_button(
                                "Download JSON",
                                json.dumps(result, indent=2),
                                "results.json"
                            )
                        elif export_format == "CSV":
                            # Convert to CSV
                            csv_data = []
                            for analysis in result.get("analyses", []):
                                csv_data.append({
                                    "Mutation": analysis.get("mutation"),
                                    "Gene": analysis.get("gene"),
                                    "Pathogenicity": analysis.get("prediction", {}).get("pathogenicity"),
                                })
                            df = pd.DataFrame(csv_data)
                            st.download_button(
                                "Download CSV",
                                df.to_csv(index=False),
                                "results.csv"
                            )
                
                else:
                    st.error(f"API Error: {resp.json().get('error')}")
            
            except Exception as e:
                st.error(f"Error: {str(e)}")


# ===== TAB 3: Research Dashboard =====
with tab3:
    st.markdown("## Research Dashboard")
    st.write("Advanced analysis tools for researchers.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### System Metrics")
        try:
            metrics = requests.get(f"{st.session_state.api_url}/metrics", timeout=5).json()
            st.metric("Total Queries", metrics["total_queries"])
            st.metric("Avg Latency (ms)", f"{metrics['avg_latency_ms']:.1f}")
            st.metric("Model Accuracy", f"{metrics['accuracy']:.1%}")
            if metrics["concept_drift_detected"]:
                st.warning("⚠️ Concept drift detected!")
        except:
            st.error("Could not fetch metrics")
    
    with col2:
        st.markdown("### Model Health")
        try:
            health = requests.get(f"{st.session_state.api_url}/model-health", timeout=5).json()
            st.write(f"Status: **{health['model_health'].upper()}**")
            st.write(f"Feedback Items: {health['overall_performance'].get('total_predictions_evaluated', 0)}")
            
            if health.get("recommendations"):
                st.markdown("#### Recommendations")
                for rec in health["recommendations"][:3]:
                    st.write(f"• {rec}")
        except:
            st.info("Model health data unavailable")


# ===== TAB 4: Feedback =====
with tab4:
    st.markdown("## Feedback & Model Monitoring")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Submit Feedback")
        if st.session_state.last_result:
            mutation = st.session_state.last_result.get("mutation", "")
            is_correct = st.radio("Was the prediction correct?", ["Yes", "No", "Uncertain"])
            notes = st.text_area("Additional notes")
            
            if st.button("Submit Feedback"):
                requests.post(
                    f"{st.session_state.api_url}/feedback",
                    json={
                        "mutation": mutation,
                        "is_correct": is_correct == "Yes",
                        "notes": notes
                    }
                )
                st.success("Feedback submitted!")
        else:
            st.info("Run an analysis first to provide feedback")


# ===== TAB 5: Documentation =====
with tab5:
    st.markdown("## GMIP Documentation")
    
    st.markdown("""
### Overview
The Genetic Mutation Intelligence Platform (GMIP) is a pharma-grade AI system for genomic mutation analysis.

### Features
- **Pathogenicity Prediction**: ML-based prediction of mutation impact
- **Multi-Factor Scoring**: Composite scoring considering multiple biological factors
- **Disease Mapping**: Association of mutations with known diseases
- **Non-Coding Analysis**: Assessment of non-coding mutations
- **Experiment Simulation**: Hypothesis generation and experimental design
- **Batch Processing**: Analyze hundreds of mutations efficiently
- **Feedback Loop**: Learn from expert feedback

### Input Format
Mutations should be formatted as: `GENE_WTAA-Position_MUTAA`
Example: `BRCA1_A123T`

### Output
Each analysis includes:
- Pathogenicity score (0.0-1.0)
- Composite risk score
- Associated diseases
- Detailed explanation
- Non-coding element analysis
- Experiment recommendations

### Support
For questions, contact: support@gmip.bio
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #999;'>"
    "GMIP v2.0.0 | Pharma-Grade Genomic AI Platform"
    "</div>",
    unsafe_allow_html=True
)
