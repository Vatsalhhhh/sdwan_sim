# Create a PowerPoint presentation for the user using python-pptx

from pptx import Presentation
from pptx.util import Inches,Pt

prs = Presentation()

def add_slide(title, bullet_points):
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    slide.shapes.title.text = title
    body = slide.shapes.placeholders[1].text_frame
    body.clear()
    for i, point in enumerate(bullet_points):
        if i == 0:
            body.text = point
        else:
            body.add_paragraph().text = point

# Slide 1 – Title
slide = prs.slides.add_slide(prs.slide_layouts[0])
slide.shapes.title.text = "INWK 6113 – Telecom and Wide Area Networks"
slide.placeholders[1].text = (
    "Final Project Presentation\n\n"
    "Enterprise Telecommunication, VoIP, DMVPN, and SD-WAN Design\n\n"
    "Vatsal Solanki (B01012361)\nDalhousie University"
)

# Slides content
add_slide("Agenda", [
    "Project Overview",
    "Telecommunication Plan",
    "VoIP Solution (Asterisk)",
    "DMVPN WAN Design",
    "SD-WAN Optimization (Python)",
    "Security & Conclusion"
])

add_slide("Project Overview", [
    "Complete enterprise networking solution",
    "Telecom planning + VoIP + WAN + SD-WAN",
    "Focus on scalability, performance, and security"
])

add_slide("Company Context", [
    "Auralink Communications (Startup)",
    "1 Headquarters, 2 Branch Offices",
    "Cloud and internal service access"
])

add_slide("WAN Environment", [
    "MPLS – Low latency, critical apps",
    "Internet – High bandwidth, low cost",
    "LTE/5G – Backup and redundancy"
])

add_slide("Application Requirements", [
    "Voice/Video – Low latency, low jitter",
    "Business Apps – Moderate tolerance",
    "Backups – Bandwidth priority"
])

add_slide("Design Goals", [
    "Active/Active WAN usage",
    "Automatic failover",
    "Weighted Round-Robin load balancing",
    "SLA-aware routing"
])

add_slide("Telecommunication Plan", [
    "Fiber + LTE backup",
    "VLAN-based LAN segmentation",
    "Secure WAN connectivity",
    "Hybrid cloud architecture"
])

add_slide("VoIP Solution – Asterisk", [
    "Linux-based Asterisk server",
    "SIP / PJSIP configuration",
    "Dial plans and voicemail",
    "Softphone testing"
])

add_slide("DMVPN Overview", [
    "Hub-and-Spoke topology",
    "GRE multipoint tunnels",
    "NHRP for dynamic discovery",
    "EIGRP routing"
])

add_slide("DMVPN Validation", [
    "NHRP registration verified",
    "Routing tables confirmed",
    "Spoke-to-spoke connectivity successful"
])

add_slide("SD-WAN Optimization", [
    "Python-based SD-WAN controller",
    "Models WAN links and applications",
    "Dynamic routing decisions"
])

add_slide("SD-WAN Features", [
    "Primary/Backup failover",
    "Weighted Round-Robin load balancing",
    "SLA-aware application routing"
])

add_slide("Security (Bonus)", [
    "RBAC and ABAC",
    "Zero-Trust model",
    "MFA and VPN",
    "Centralized authentication"
])

add_slide("Conclusion", [
    "End-to-end enterprise solution",
    "Secure, scalable, and intelligent",
    "Industry-relevant design"
])

add_slide("Thank You", [
    "Questions?"
])

# Save the presentation
file_path = "/mnt/data/INWK_6113_Final_Project_Presentation_Vatsal_Solanki.pptx"
prs.save(file_path)

