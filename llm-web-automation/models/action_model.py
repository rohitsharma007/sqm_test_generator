"""
Data models for web automation actions.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ActionType(str, Enum):
    """Types of web actions"""
    NAVIGATE = "navigate"
    CLICK = "click"
    FILL = "fill"
    SELECT = "select"
    SUBMIT = "submit"
    WAIT = "wait"
    SCROLL = "scroll"
    HOVER = "hover"
    DRAG_DROP = "drag_drop"
    UPLOAD = "upload"
    DOWNLOAD = "download"
    SWITCH_TAB = "switch_tab"
    SWITCH_FRAME = "switch_frame"
    ALERT_ACCEPT = "alert_accept"
    ALERT_DISMISS = "alert_dismiss"
    SCREENSHOT = "screenshot"
    EXTRACT = "extract"
    ASSERT = "assert"


class SelectorType(str, Enum):
    """Types of element selectors"""
    CSS = "css"
    XPATH = "xpath"
    ID = "id"
    NAME = "name"
    CLASS = "class"
    TAG = "tag"
    LINK_TEXT = "link_text"
    PARTIAL_LINK_TEXT = "partial_link_text"
    AI_GENERATED = "ai_generated"


class ElementSelector(BaseModel):
    """Element selector with fallbacks"""
    primary: str = Field(..., description="Primary selector")
    type: SelectorType = Field(default=SelectorType.CSS)
    fallbacks: List[str] = Field(default_factory=list, description="Fallback selectors")
    text_content: Optional[str] = Field(None, description="Expected text content")
    attributes: Dict[str, str] = Field(default_factory=dict, description="Element attributes")

    class Config:
        use_enum_values = True


class WebAction(BaseModel):
    """Single web automation action"""
    step: int = Field(..., description="Action step number")
    action: ActionType = Field(..., description="Action type")
    description: str = Field(..., description="Human-readable description")
    element: Optional[ElementSelector] = Field(None, description="Target element")
    value: Optional[str] = Field(None, description="Input value")
    url: Optional[str] = Field(None, description="URL for navigation")
    timeout: int = Field(default=10, description="Timeout in seconds")
    wait_condition: Optional[str] = Field(None, description="Wait condition")
    screenshot: bool = Field(default=False, description="Capture screenshot after action")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    timestamp: Optional[datetime] = Field(None, description="Action timestamp")

    class Config:
        use_enum_values = True


class PageState(BaseModel):
    """State of the page at a point in time"""
    url: str = Field(..., description="Current URL")
    title: str = Field(..., description="Page title")
    cookies: List[Dict[str, Any]] = Field(default_factory=list)
    local_storage: Dict[str, str] = Field(default_factory=dict)
    session_storage: Dict[str, str] = Field(default_factory=dict)
    screenshot_path: Optional[str] = None
    dom_snapshot: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class AuthenticationFlow(BaseModel):
    """Authentication flow details"""
    type: str = Field(..., description="Auth type: form, oauth, saml, etc.")
    login_url: str = Field(..., description="Login page URL")
    credentials: Dict[str, str] = Field(default_factory=dict, description="Credentials (encrypted)")
    pre_auth_actions: List[WebAction] = Field(default_factory=list)
    post_auth_validation: Optional[str] = Field(None, description="How to validate auth success")


class NavigationFlow(BaseModel):
    """Multi-page navigation flow"""
    name: str = Field(..., description="Flow name")
    starting_url: str = Field(..., description="Starting URL")
    authentication: Optional[AuthenticationFlow] = None
    pages: List[str] = Field(default_factory=list, description="Pages to visit")
    actions: List[WebAction] = Field(..., description="All actions in sequence")
    assertions: List[Dict[str, Any]] = Field(default_factory=list, description="Assertions to validate")


class AutomationSession(BaseModel):
    """Complete automation session"""
    session_id: str = Field(..., description="Unique session ID")
    created_at: datetime = Field(default_factory=datetime.now)
    prompt: Optional[str] = Field(None, description="Original natural language prompt")
    starting_url: str = Field(..., description="Starting URL")
    browser: str = Field(default="chrome", description="Browser used")
    viewport: Dict[str, int] = Field(
        default_factory=lambda: {"width": 1920, "height": 1080}
    )
    authentication: Optional[AuthenticationFlow] = None
    navigation_flow: Optional[NavigationFlow] = None
    actions: List[WebAction] = Field(default_factory=list)
    page_states: List[PageState] = Field(default_factory=list)
    network_logs: List[Dict[str, Any]] = Field(default_factory=list)
    console_logs: List[Dict[str, Any]] = Field(default_factory=list)
    screenshots: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    completed: bool = Field(default=False)
    error: Optional[str] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ElementInfo(BaseModel):
    """Information about a detected element"""
    tag: str
    selector: ElementSelector
    text: Optional[str] = None
    attributes: Dict[str, str] = Field(default_factory=dict)
    position: Dict[str, float] = Field(default_factory=dict)
    visible: bool = True
    interactive: bool = True
    role: Optional[str] = None
    purpose: Optional[str] = None  # AI-inferred purpose
