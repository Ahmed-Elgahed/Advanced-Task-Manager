import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import json
import random

st.set_page_config(
    page_title="Advanced Task Manager",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

class TaskManager:
    def __init__(self):
        self.load_tasks()
    
    def load_tasks(self):
        if 'tasks' not in st.session_state:
            st.session_state.tasks = []
            self.initialize_sample_data()
    
    def initialize_sample_data(self):
        sample_tasks = [
            {
                'id': 1,
                'title': 'Complete project proposal',
                'description': 'Finish the quarterly project proposal document',
                'priority': 'High',
                'category': 'Work',
                'due_date': (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                'completed': False,
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M"),
                'tags': ['urgent', 'documentation']
            },
            {
                'id': 2,
                'title': 'Team meeting preparation',
                'description': 'Prepare slides for weekly team meeting',
                'priority': 'Medium',
                'category': 'Work',
                'due_date': (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
                'completed': True,
                'created_at': (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d %H:%M"),
                'completed_at': datetime.now().strftime("%Y-%m-%d %H:%M"),
                'tags': ['meeting', 'presentation']
            }
        ]
        st.session_state.tasks.extend(sample_tasks)
    
    def add_task(self, title, description, priority, due_date, category, tags):
        task = {
            'id': max([task['id'] for task in st.session_state.tasks], default=0) + 1,
            'title': title,
            'description': description,
            'priority': priority,
            'category': category,
            'due_date': due_date,
            'completed': False,
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M"),
            'tags': tags,
            'completed_at': None
        }
        st.session_state.tasks.append(task)
        st.success("✅ Task added successfully!")
    
    def complete_task(self, task_id):
        for task in st.session_state.tasks:
            if task['id'] == task_id:
                task['completed'] = True
                task['completed_at'] = datetime.now().strftime("%Y-%m-%d %H:%M")
                break
    
    def delete_task(self, task_id):
        st.session_state.tasks = [task for task in st.session_state.tasks if task['id'] != task_id]
        st.success("🗑️ Task deleted successfully!")
    
    def update_task(self, task_id, **kwargs):
        for task in st.session_state.tasks:
            if task['id'] == task_id:
                for key, value in kwargs.items():
                    task[key] = value
                break
    
    def get_tasks_by_status(self, completed=False):
        return [task for task in st.session_state.tasks if task['completed'] == completed]
    
    def get_tasks_by_priority(self, priority):
        return [task for task in st.session_state.tasks if task['priority'] == priority and not task['completed']]

def init_session_state():
    if 'dark_mode' not in st.session_state:
        st.session_state.dark_mode = False
    if 'view_mode' not in st.session_state:
        st.session_state.view_mode = "Grid"

def apply_custom_styles():
    st.markdown("""
    <style>
    .task-card {
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        border-left: 5px solid;
        transition: transform 0.2s ease;
    }
    .task-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
    }
    .high-priority { border-left-color: #ff4b4b; background-color: #fff5f5; }
    .medium-priority { border-left-color: #ffa500; background-color: #fffaf0; }
    .low-priority { border-left-color: #00cc96; background-color: #f0fff4; }
    .completed-task { border-left-color: #808080; background-color: #f8f9fa; opacity: 0.7; }
    
    .metric-card {
        padding: 1rem;
        border-radius: 10px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        text-align: center;
    }
    
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    </style>
    """, unsafe_allow_html=True)

def show_quick_stats(task_manager):
    col1, col2, col3, col4 = st.columns(4)
    
    total_tasks = len(task_manager.tasks)
    completed_tasks = len(task_manager.get_tasks_by_status(completed=True))
    active_tasks = len(task_manager.get_tasks_by_status(completed=False))
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    with col1:
        st.metric("Total Tasks", total_tasks)
    with col2:
        st.metric("Active Tasks", active_tasks)
    with col3:
        st.metric("Completed", completed_tasks)
    with col4:
        st.metric("Completion Rate", f"{completion_rate:.1f}%")
    
    st.progress(completion_rate / 100)

def show_add_task_form(task_manager):
    st.header("➕ Add New Task")
    
    with st.form("task_form", clear_on_submit=True):
        col1, col2 = st.columns([2, 1])
        
        with col1:
            title = st.text_input("Task Title", placeholder="Enter task title...")
            description = st.text_area("Description", placeholder="Enter task description...", height=100)
            tags = st.text_input("Tags (comma separated)", placeholder="urgent, important, meeting")
        
        with col2:
            priority = st.selectbox("Priority", ["Low", "Medium", "High"])
            category = st.selectbox("Category", ["Work", "Personal", "Study", "Health", "Shopping", "Other"])
            due_date = st.date_input("Due Date", min_value=datetime.today())
        
        submitted = st.form_submit_button("🚀 Add Task", use_container_width=True)
        
        if submitted:
            if title.strip():
                tag_list = [tag.strip() for tag in tags.split(",")] if tags else []
                task_manager.add_task(
                    title, description, priority, 
                    due_date.strftime("%Y-%m-%d"), category, tag_list
                )
            else:
                st.error("Please enter a task title")

def show_task_grid(task_manager, tasks):
    cols = st.columns(3)
    for idx, task in enumerate(tasks):
        with cols[idx % 3]:
            priority_class = ""
            if task['completed']:
                priority_class = "completed-task"
            elif task['priority'] == "High":
                priority_class = "high-priority"
            elif task['priority'] == "Medium":
                priority_class = "medium-priority"
            else:
                priority_class = "low-priority"
            
            st.markdown(f'<div class="task-card {priority_class}">', unsafe_allow_html=True)
            
            st.subheader(f"{'✅ ' if task['completed'] else '📝 '}{task['title']}")
            st.write(task['description'])
            
            col1, col2 = st.columns([2, 1])
            with col1:
                st.caption(f"**Category:** {task['category']}")
                st.caption(f"**Priority:** {task['priority']}")
                st.caption(f"**Due:** {task['due_date']}")
                
                if task.get('tags'):
                    st.write(" ".join([f"🏷️{tag}" for tag in task['tags']]))
            
            with col2:
                if not task['completed']:
                    if st.button("Complete", key=f"complete_{task['id']}", use_container_width=True):
                        task_manager.complete_task(task['id'])
                        st.rerun()
                if st.button("Delete", key=f"delete_{task['id']}", use_container_width=True):
                    task_manager.delete_task(task['id'])
                    st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)

def show_task_list(task_manager, tasks):
    for task in tasks:
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.write(f"**{task['title']}**")
            st.caption(task['description'])
            st.caption(f"Category: {task['category']} | Priority: {task['priority']} | Due: {task['due_date']}")
        
        with col2:
            status = "✅ Completed" if task['completed'] else "🟡 Pending"
            st.write(status)
        
        with col3:
            if not task['completed']:
                if st.button("Complete", key=f"complete_{task['id']}"):
                    task_manager.complete_task(task['id'])
                    st.rerun()
            if st.button("Delete", key=f"delete_{task['id']}"):
                task_manager.delete_task(task['id'])
                st.rerun()
        
        st.divider()

def show_tasks_view(task_manager):
    st.header("📋 Task Overview")
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        view_option = st.radio("View:", ["All Tasks", "Active Tasks", "Completed Tasks"], horizontal=True)
    
    with col2:
        priority_filter = st.selectbox("Priority:", ["All", "High", "Medium", "Low"])
    
    with col3:
        st.session_state.view_mode = st.selectbox("View Mode:", ["Grid", "List"])
    
    if view_option == "All Tasks":
        tasks_to_show = task_manager.tasks
    elif view_option == "Active Tasks":
        tasks_to_show = task_manager.get_tasks_by_status(completed=False)
    else:
        tasks_to_show = task_manager.get_tasks_by_status(completed=True)
    
    if priority_filter != "All":
        tasks_to_show = [task for task in tasks_to_show if task['priority'] == priority_filter]
    
    if not tasks_to_show:
        st.info("No tasks found matching your criteria")
        return
    
    if st.session_state.view_mode == "Grid":
        show_task_grid(task_manager, tasks_to_show)
    else:
        show_task_list(task_manager, tasks_to_show)

def show_analytics(task_manager):
    st.header("📊 Analytics & Insights")
    
    if not task_manager.tasks:
        st.info("No data available for analytics")
        return
    
    df = pd.DataFrame(task_manager.tasks)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Task Distribution by Priority")
        priority_data = df[df['completed'] == False]['priority'].value_counts()
        
        st.write("**Active Tasks by Priority:**")
        for priority, count in priority_data.items():
            st.write(f"• {priority}: {count} tasks")
        
        st.metric("High Priority Tasks", len(task_manager.get_tasks_by_priority("High")))
    
    with col2:
        st.subheader("Completion Rate by Category")
        category_stats = df.groupby('category')['completed'].mean() * 100
        
        st.write("**Completion Rates:**")
        for category, rate in category_stats.items():
            st.write(f"• {category}: {rate:.1f}%")
        
        total_completion = (len(task_manager.get_tasks_by_status(completed=True)) / len(task_manager.tasks)) * 100
        st.metric("Overall Completion", f"{total_completion:.1f}%")
    
    st.subheader("Productivity Overview")
    
    today = datetime.now().date()
    overdue_tasks = []
    due_soon = []
    
    for task in task_manager.get_tasks_by_status(completed=False):
        due_date = datetime.strptime(task['due_date'], "%Y-%m-%d").date()
        days_until_due = (due_date - today).days
        
        if days_until_due < 0:
            overdue_tasks.append(task)
        elif days_until_due <= 2:
            due_soon.append(task)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Overdue Tasks", len(overdue_tasks))
        if overdue_tasks:
            st.warning(f"🚨 {len(overdue_tasks)} tasks are overdue!")
    
    with col2:
        st.metric("Due Soon", len(due_soon))
        if due_soon:
            st.info(f"⏰ {len(due_soon)} tasks due in next 2 days")

def show_advanced_features(task_manager):
    st.header("⚡ Advanced Features")
    
    tab1, tab2, tab3 = st.tabs(["Smart Suggestions", "Export Data", "Settings"])
    
    with tab1:
        st.subheader("AI-Powered Suggestions")
        
        active_tasks = task_manager.get_tasks_by_status(completed=False)
        if active_tasks:
            high_priority_tasks = [task for task in active_tasks if task['priority'] == 'High']
            overdue_tasks = []
            
            today = datetime.now().date()
            for task in active_tasks:
                due_date = datetime.strptime(task['due_date'], "%Y-%m-%d").date()
                if due_date < today:
                    overdue_tasks.append(task)
            
            if high_priority_tasks:
                st.warning(f"🚨 You have {len(high_priority_tasks)} high-priority tasks")
                for task in high_priority_tasks[:3]:
                    st.write(f"• {task['title']} (Due: {task['due_date']})")
            
            if overdue_tasks:
                st.error(f"⏰ You have {len(overdue_tasks)} overdue tasks")
                for task in overdue_tasks[:3]:
                    st.write(f"• {task['title']} (Was due: {task['due_date']})")
            
            st.success(f"💪 You're doing great! {len(task_manager.get_tasks_by_status(completed=True))} tasks completed!")
        else:
            st.success("🎉 All caught up! No active tasks.")
    
    with tab2:
        st.subheader("Export Task Data")
        
        if st.button("Export to JSON"):
            json_data = json.dumps(task_manager.tasks, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_data,
                file_name="tasks_export.json",
                mime="application/json"
            )
        
        if st.button("Export to CSV"):
            df = pd.DataFrame(task_manager.tasks)
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="tasks_export.csv",
                mime="text/csv"
            )
    
    with tab3:
        st.subheader("Application Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.session_state.dark_mode = st.toggle("Dark Mode")
            st.session_state.notifications = st.toggle("Desktop Notifications")
        
        with col2:
            st.session_state.auto_save = st.toggle("Auto Save")
            st.selectbox("Default View", ["Grid", "List"])
        
        if st.button("Clear All Data", type="secondary"):
            if st.checkbox("I understand this will delete all tasks"):
                st.session_state.tasks = []
                st.success("All data cleared successfully!")
                st.rerun()

def main():
    init_session_state()
    apply_custom_styles()
    
    st.title("🚀 Advanced Task Manager")
    st.markdown("### Your intelligent companion for productivity")
    
    task_manager = TaskManager()
    
    show_quick_stats(task_manager)
    
    sidebar = st.sidebar
    sidebar.title("Navigation")
    
    menu_options = [
        "Add New Task",
        "View Tasks", 
        "Analytics",
        "Advanced Features"
    ]
    
    choice = sidebar.selectbox("Go to", menu_options)
    
    sidebar.markdown("---")
    sidebar.markdown("### Quick Actions")
    
    if sidebar.button("🎯 Mark All Complete"):
        for task in task_manager.get_tasks_by_status(completed=False):
            task_manager.complete_task(task['id'])
        st.rerun()
    
    if sidebar.button("🔄 Refresh Data"):
        st.rerun()
    
    sidebar.markdown("---")
    sidebar.markdown("### Statistics")
    sidebar.write(f"Total Tasks: {len(task_manager.tasks)}")
    sidebar.write(f"Completed: {len(task_manager.get_tasks_by_status(completed=True))}")
    sidebar.write(f"Pending: {len(task_manager.get_tasks_by_status(completed=False))}")

    if choice == "Add New Task":
        show_add_task_form(task_manager)
    elif choice == "View Tasks":
        show_tasks_view(task_manager)
    elif choice == "Analytics":
        show_analytics(task_manager)
    elif choice == "Advanced Features":
        show_advanced_features(task_manager)

if __name__ == "__main__":
    main()
    
#cd C:\Users\ASUS\Downloads
#streamlit run "Advanced Task Manager.py"