import streamlit as st
import pandas as pd

st.set_page_config(page_title="Entity Linkage Evaluator", layout="wide")

# Initialize session state
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'df' not in st.session_state:
    st.session_state.df = None
if 'original_evaluations' not in st.session_state:
    st.session_state.original_evaluations = {}

loc_df = pd.read_csv('locationdata.csv')
loc_data = dict(zip(loc_df['glob_id'], loc_df['pref_label']))

# Title
st.title("🔗 Entity Linkage Evaluation Tool")

# Sidebar for file upload
with st.sidebar:
    st.header("📁 Data Input")
    
    st.info("First run: `python prepare_data.py links.csv globPersons.db`")
    
    csv_file = st.file_uploader("Upload prepared CSV file", type=['csv'])
    
    if csv_file:
        # Load CSV only once
        if st.session_state.df is None:
            st.session_state.df = pd.read_csv(csv_file)
            # Store original evaluations
            if 'evaluation' in st.session_state.df.columns:
                st.session_state.original_evaluations = st.session_state.df['evaluation'].to_dict()
        
        st.success(f"✓ Loaded {len(st.session_state.df)} records")
        
        # Progress
        evaluated = (st.session_state.df['evaluation'] != '').sum()
        st.metric("Progress", f"{evaluated}/{len(st.session_state.df)}")
        
        st.divider()
        
        # Navigation
        st.header("🧭 Navigation")
        
        # Jump to specific record
        jump_to = st.number_input(
            "Jump to record",
            min_value=1,
            max_value=len(st.session_state.df),
            value=st.session_state.current_index + 1
        )
        if st.button("Go"):
            st.session_state.current_index = jump_to - 1
            st.rerun()
        
        # Filter options
        st.subheader("Filters")
        filter_option = st.radio(
            "Show",
            ["All", "Unevaluated", "Accepted", "Rejected", "Uncertain"]
        )
        
        if st.button("Apply Filter"):
            df = st.session_state.df
            if filter_option == "Unevaluated":
                for i, row in df.iterrows():
                    if pd.isna(row['evaluation']) or row['evaluation'] == '':
                        st.session_state.current_index = i
                        break
            elif filter_option != "All":
                for i, row in df.iterrows():
                    if str(row['evaluation']).lower() == filter_option.lower():
                        st.session_state.current_index = i
                        break
            st.rerun()
        
        # Statistics
        st.divider()
        st.subheader("📊 Statistics")
        df = st.session_state.df
        total = len(df)
        evaluated_count = (df['evaluation'] != '').sum()
        accepted = (df['evaluation'] == 'Accepted').sum()
        rejected = (df['evaluation'] == 'Rejected').sum()
        uncertain = (df['evaluation'] == 'Uncertain').sum()
        
        st.write(f"**Total:** {total}")
        st.write(f"**Evaluated:** {evaluated_count}")
        st.write(f"**Accepted:** {accepted}")
        st.write(f"**Rejected:** {rejected}")
        st.write(f"**Uncertain:** {uncertain}")

# Main content
if st.session_state.df is not None:
    df = st.session_state.df
    idx = st.session_state.current_index
    
    if idx < len(df):
        row = df.iloc[idx]
        
        # Header with navigation
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if st.button("⬅️ Previous", disabled=(idx == 0)):
                st.session_state.current_index -= 1
                st.rerun()
        with col2:
            st.subheader(f"Record {idx + 1} of {len(df)}")
        with col3:
            if st.button("Next ➡️", disabled=(idx == len(df) - 1)):
                st.session_state.current_index += 1
                st.rerun()
        
        st.divider()
        
        # Display comparison
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("### 📄 Source Entity")
            st.markdown(f"**URI:** `{row['URI_from']}`")
            st.markdown(f"**Appellation:** {row['appellation_from']}")
            st.markdown(f"**Year:** {row['year_from']}")
            
            # Display additional information
            if pd.notna(row['original_label_from']) and row['original_label_from']:
                st.markdown("**Additional Information:**")
                if row['original_label_from'] != 'ERROR':
                    labels = str(row['original_label_from']).split(' | ')
                    locations = str(row['location_from']).split(' | ')
                    for label, location in zip(labels, locations):
                        st.write(f"- activeAs: {label}")
                        st.write(f"- Location: {location}")
                        st.write(f"- Location Name: {loc_data[location]}")
                        st.write("\n")
                else:
                    st.error(f"Database error: {row['location_from']}")
            else:
                st.info("No additional data found")
        
        with col_right:
            st.markdown("### 📄 Target Entity")
            st.markdown(f"**URI:** `{row['URI_to']}`")
            st.markdown(f"**Appellation:** {row['appellation_to']}")
            st.markdown(f"**Year:** {row['year_to']}")
            
            # Display additional information
            if pd.notna(row['original_label_to']) and row['original_label_to']:
                st.markdown("**Additional Information:**")
                if row['original_label_to'] != 'ERROR':
                    labels = str(row['original_label_to']).split(' | ')
                    locations = str(row['location_to']).split(' | ')
                    for label, location in zip(labels, locations):
                        st.write(f"- activeAs: {label}")
                        st.write(f"- Location: {location}")
                        st.write(f"- Location Name: {loc_data[location]}")
                        st.write("\n")
                else:
                    st.error(f"Database error: {row['location_to']}")
            else:
                st.info("No additional data found")
        
        # Similarity score
        st.divider()
        st.metric("Similarity Score", f"{row['similarity_score']:.2f}%")
        
        # Evaluation section
        st.divider()
        st.markdown("### ✅ Evaluation")
        
        # Get current evaluation
        current_eval = row['evaluation'] if pd.notna(row['evaluation']) and row['evaluation'] else ""
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Accept", use_container_width=True):
                st.session_state.df.at[idx, 'evaluation'] = "Accepted"
                if idx < len(df) - 1:
                    st.session_state.current_index += 1
                st.rerun()
        
        with col2:
            if st.button("❌ Reject", use_container_width=True):
                st.session_state.df.at[idx, 'evaluation'] = "Rejected"
                if idx < len(df) - 1:
                    st.session_state.current_index += 1
                st.rerun()
        
        with col3:
            if st.button("❓ Uncertain", use_container_width=True):
                st.session_state.df.at[idx, 'evaluation'] = "Uncertain"
                if idx < len(df) - 1:
                    st.session_state.current_index += 1
                st.rerun()
        
        with col4:
            if st.button("⏭️ Skip", use_container_width=True):
                if idx < len(df) - 1:
                    st.session_state.current_index += 1
                st.rerun()
        
        # Show current evaluation status
        if current_eval:
            status_emoji = {"Accepted": "✅", "Rejected": "❌", "Uncertain": "❓"}
            st.info(f"{status_emoji.get(current_eval, '')} Current evaluation: **{current_eval}**")
        
        # Notes section
        current_notes = row['notes'] if pd.notna(row['notes']) and row['notes'] else ""
        notes = st.text_area("Notes (optional)", value=current_notes, key=f"notes_{idx}")
        
        if notes != current_notes:
            st.session_state.df.at[idx, 'notes'] = notes
        
        # Export section
        st.divider()
        st.markdown("### 💾 Export Results")
        
        csv = st.session_state.df.to_csv(index=False)
        st.download_button(
            label="📥 Download Evaluated CSV",
            data=csv,
            file_name="evaluated_links.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    else:
        st.success("🎉 All records reviewed!")
        csv = st.session_state.df.to_csv(index=False)
        st.download_button(
            label="📥 Download Final Results",
            data=csv,
            file_name="evaluated_links_final.csv",
            mime="text/csv",
            use_container_width=True
        )

else:
    st.info("👆 Please upload the prepared CSV file to begin evaluation.")
    
    st.markdown("""
    ### Instructions:
    
    **Step 1: Prepare the data**
    ```bash
    python prepare_data.py links.csv globPersons.db evaluation_data.csv
    ```
    
    **Step 2: Run the Streamlit app**
    ```bash
    streamlit run app.py
    ```
    
    **Step 3: Evaluate**
    1. Upload the prepared CSV file (evaluation_data.csv)
    2. Review each linkage pair with additional context
    3. Evaluate each link as Accepted, Rejected, or Uncertain
    4. Add optional notes for any record
    5. Download the updated CSV with your evaluations
    
    ---
    
    ### Features:
    - 📊 Side-by-side entity comparison
    - 🔍 Pre-loaded database information (no waiting!)
    - 🧭 Easy navigation and filtering
    - 📝 Optional notes per record
    - 💾 Export anytime with all your evaluations
    """)
