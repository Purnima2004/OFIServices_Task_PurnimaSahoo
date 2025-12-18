import streamlit as st

def render_sidebar():
    """
    Renders the consistent custom sidebar and injects global CSS.
    """
    
    # Global CSS injection for cleanliness and sidebar styling
    st.markdown("""
    <style>
        /* Global Styles */
        .main {
            background-color: #ffffff;
        }
        
        /* Typography */
        h1, h2, h3 {
            font-family: 'Inter', sans-serif;
            color: #111827;
        }
        p {
            color: #6b7280;
        }
        
        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e5e7eb;
            box-shadow: 4px 0 15px rgba(0,0,0,0.02);
        }
        
        /* Sidebar Links (Navigation) */
        div[data-testid="stSidebarNav"] li div a {
            border-radius: 8px;
            padding: 0.5rem 1rem;
            margin-bottom: 0.25rem;
            transition: all 0.2s;
        }
        
        div[data-testid="stSidebarNav"] li div a:hover {
            background-color: #ecfdf5; /* Teal-50 */
            color: #059669; /* Teal-600 */
        }
        
        /* Nav Header */
        .sidebar-header {
            padding: 1rem 0.5rem;
            margin-bottom: 1rem;
            border-bottom: 2px solid #10b981;
        }
        
        .sidebar-header h2 {
            font-size: 1.5rem;
            font-weight: 700;
            margin: 0;
            color: #111827;
        }
        .sidebar-header span {
            font-size: 0.8rem;
            color: #6b7280;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        /* Card Styles for Main Content (Reuse across pages if needed) */
        .card-container {
            display: flex;
            flex-direction: column;
            height: 100%;
            padding: 1.5rem;
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 12px;
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }
        
         .card-container:hover {
            transform: translateY(-4px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            border-color: #10b981;
        }

    </style>
    """, unsafe_allow_html=True)

    # Sidebar Content
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <h2>🧊 NexGen</h2>
            <span>Logistics AI</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 📡 Live Dashboard")
        st.success("● System Online")
        
        st.markdown("---")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Nodes", "5")
        with col_b:
            st.metric("SKUs", "50+")
            
        st.markdown("---")
        
        st.markdown("""
        <div style="background: #eff6ff; padding: 10px; border-radius: 8px; border: 1px solid #dbeafe;">
            <small><strong>💡 Pro Tip:</strong><br>Check 'Simulation' for cost impact.</small>
        </div>
        """, unsafe_allow_html=True)
