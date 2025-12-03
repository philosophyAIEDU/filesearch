import streamlit as st
import time
import os
import re
import tempfile
from google import genai
from google.genai import types

# --- 1. 페이지 기본 설정 ---
st.set_page_config(
    page_title="🎓 교육자를 위한 AI 수업 준비 도우미",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 커스텀 CSS ---
st.markdown("""
<style>
    .process-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
    }
    .step-complete {
        background-color: #10b981;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
        color: white;
        font-weight: bold;
    }
    .step-processing {
        background-color: #f59e0b;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
        color: white;
        font-weight: bold;
        animation: pulse 1.5s infinite;
    }
    .step-pending {
        background-color: #6b7280;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
        color: white;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }
    .citation-card {
        background-color: #f0f9ff;
        border-left: 4px solid #3b82f6;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        color: #000000;
    }
    .citation-card h4 {
        color: #000000;
        margin-top: 0;
    }
    .citation-card p {
        color: #000000;
    }
    .citation-card strong {
        color: #000000;
    }
    .teacher-tip {
        background-color: #fef3c7;
        border-left: 4px solid #f59e0b;
        padding: 15px;
        margin: 10px 0;
        border-radius: 5px;
        color: #000000;
    }
    .teacher-tip h4 {
        color: #000000;
        margin-top: 0;
    }
    .teacher-tip p {
        color: #000000;
        margin-bottom: 0;
    }
    .teacher-tip strong {
        color: #000000;
    }
</style>
""", unsafe_allow_html=True)

st.title("🎓 교육자를 위한 AI 수업 준비 도우미")
st.markdown("""
### Gemini File Search로 수업 준비 시간을 단축하세요!
수업 자료(PDF)를 업로드하면 AI가 자동으로 분석하여 **핵심 내용 추출**, **예제 문제 생성**, **요약** 등을 제공합니다.  
모든 답변에는 **정확한 출처(페이지, 문단)**가 포함됩니다.
""")

# --- 2. File Search 작동 원리 설명 탭 ---
tab1, tab2 = st.tabs(["📚 수업 준비 도구", "🔍 File Search 작동 원리"])

with tab2:
    st.markdown("""
    <div class="process-box">
    <h3>🤖 Gemini File Search는 어떻게 작동할까요?</h3>
    <p>교육자분들이 이 앱을 사용하시면서 AI가 어떻게 문서를 이해하고 답변하는지 배울 수 있습니다!</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.info("📌 **지원 모델**: File Search 기능은 **Gemini 2.5 Flash**와 **Gemini 2.5 Pro** 모델에서만 지원됩니다.", icon="ℹ️")
    
    st.divider()
    
    # 파일 검색의 색인 생성 및 쿼리 프로세스 다이어그램
    st.markdown("## 🔄 파일 검색의 전체 프로세스")
    
    st.markdown("""
    <div class="process-box">
    <h3>📊 Gemini File Search의 두 가지 주요 프로세스</h3>
    <p>File Search는 크게 <strong>색인 생성(Indexing)</strong>과 <strong>쿼리 처리(Querying)</strong> 두 단계로 작동합니다.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 프로세스 1: 색인 생성 (오프라인)
    st.markdown("### 📥 1. 색인 생성 프로세스 (오프라인 - 한 번만 실행)")
    
    st.markdown("""
    <div style="background: linear-gradient(to right, #e0f2fe, #dbeafe); padding: 20px; border-radius: 10px; margin: 10px 0;">
    """, unsafe_allow_html=True)
    
    col_index1, col_index2, col_index3, col_index4 = st.columns(4)
    
    with col_index1:
        st.markdown("""
        <div style="text-align: center;">
        <h1 style="font-size: 3em;">📄</h1>
        <h4>문서</h4>
        <p style="font-size: 0.9em;">PDF, TXT 등<br>수업 자료</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_index2:
        st.markdown("""
        <div style="text-align: center;">
        <h1 style="font-size: 3em;">📦</h1>
        <h4>파일 저장소</h4>
        <p style="font-size: 0.9em;">Google 서버에<br>안전하게 보관</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_index3:
        st.markdown("""
        <div style="text-align: center;">
        <h1 style="font-size: 3em;">🧮</h1>
        <h4>임베딩 모델</h4>
        <p style="font-size: 0.9em;">텍스트를<br>숫자 벡터로 변환</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_index4:
        st.markdown("""
        <div style="text-align: center;">
        <h1 style="font-size: 3em;">🗄️</h1>
        <h4>벡터 DB</h4>
        <p style="font-size: 0.9em;">검색 가능한<br>형태로 저장</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.success("✅ **이 과정은 파일 업로드 시 자동으로 한 번만 실행됩니다. 여러분이 앱에서 파일을 업로드할 때 보는 바로 그 과정입니다!**")
    
    st.divider()
    
    # 프로세스 2: 쿼리 처리 (실시간)
    st.markdown("### 🔍 2. 쿼리 처리 프로세스 (실시간 - 질문할 때마다 실행)")
    
    st.markdown("""
    <div style="background: linear-gradient(to right, #fef3c7, #fde68a); padding: 20px; border-radius: 10px; margin: 10px 0;">
    """, unsafe_allow_html=True)
    
    # 단계별 설명
    col_q1, col_q2 = st.columns([1, 1])
    
    with col_q1:
        st.markdown("""
        #### 🎯 단계 1: 질문 분석
        """)
        st.code("""
👤 사용자
  ↓
  "핵심 개념은 무엇인가요?"
  ↓
💎 Gemini가 먼저 판단
  ↓
❓ "이 질문에 외부 지식이 필요한가?"
        """, language="text")
        
        st.markdown("""
        <div class="citation-card">
        <h4>🤔 Gemini의 판단</h4>
        <p><strong>YES (외부 지식 필요)</strong></p>
        <p>→ 업로드된 문서를 검색합니다<br>
        → 다음 단계로 진행</p>
        <p><strong>NO (외부 지식 불필요)</strong></p>
        <p>→ 일반 상식으로 답변 가능<br>
        → 바로 답변 생성</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_q2:
        st.markdown("""
        #### 🔎 단계 2: 문서 검색 (YES인 경우)
        """)
        st.code("""
🔄 검색 쿼리 생성
  ↓
  "핵심 개념" → 벡터로 변환
  ↓
🧮 임베딩 모델
  ↓
  질문을 숫자 벡터로 변환
  ↓
🗄️ 벡터 DB 검색
  ↓
  유사한 벡터 찾기 (의미 검색)
  ↓
📄 관련 문서 조각(Context) 추출
        """, language="text")
        
        st.markdown("""
        <div class="citation-card">
        <h4>💡 여러 번 검색 가능</h4>
        <p>"Can be multiple times"<br>
        → 하나의 질문에서 여러 검색 쿼리 생성 가능<br>
        → 더 정확한 정보 수집</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # 단계 3: 답변 생성
    st.markdown("""
    <div style="background: linear-gradient(to right, #dcfce7, #bbf7d0); padding: 20px; border-radius: 10px; margin: 10px 0;">
    """, unsafe_allow_html=True)
    
    st.markdown("""
    #### ✨ 단계 3: 최종 답변 생성
    """)
    
    col_final1, col_final2, col_final3 = st.columns(3)
    
    with col_final1:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
        <h1 style="font-size: 3em;">📚</h1>
        <h4>컨텍스트 준비</h4>
        <p>검색된 문서 조각들을<br>Gemini에게 전달</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_final2:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
        <h1 style="font-size: 3em;">💎</h1>
        <h4>Gemini 답변 생성</h4>
        <p>컨텍스트를 바탕으로<br>자연스러운 답변 작성</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_final3:
        st.markdown("""
        <div style="text-align: center; padding: 15px;">
        <h1 style="font-size: 3em;">📝</h1>
        <h4>최종 답변</h4>
        <p>답변 + 출처 정보<br>사용자에게 전달</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.success("✅ **이 과정이 여러분이 질문을 입력할 때마다 실시간으로 일어나는 일입니다!**")
    
    st.divider()
    
    # 핵심 포인트 정리
    st.markdown("### 🎯 핵심 포인트")
    
    col_key1, col_key2, col_key3 = st.columns(3)
    
    with col_key1:
        st.markdown("""
        <div class="citation-card">
        <h4>🧠 지능적 판단</h4>
        <p>Gemini가 먼저 질문을 분석하여<br>
        <strong>"문서 검색이 필요한가?"</strong>를 판단합니다.</p>
        <p>→ 불필요한 검색 방지<br>
        → 빠른 응답 속도</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_key2:
        st.markdown("""
        <div class="citation-card">
        <h4>🔄 반복 검색</h4>
        <p>한 질문에 대해<br>
        <strong>여러 번 검색</strong>을 수행할 수 있습니다.</p>
        <p>→ 더 많은 정보 수집<br>
        → 더 정확한 답변</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col_key3:
        st.markdown("""
        <div class="citation-card">
        <h4>📍 출처 추적</h4>
        <p>어떤 문서 조각(Context)을<br>
        사용했는지 <strong>자동 기록</strong>됩니다.</p>
        <p>→ Grounding Metadata<br>
        → 신뢰할 수 있는 답변</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="teacher-tip">
    <h4>🎓 교육자를 위한 설명 팁</h4>
    <p><strong>학생들에게 이렇게 설명해보세요:</strong></p>
    <p>1️⃣ <strong>색인 생성</strong> = 도서관에 책을 정리하는 과정 (한 번만 수행)<br>
    2️⃣ <strong>쿼리 처리</strong> = 사서가 책을 찾아주는 과정 (질문할 때마다)<br>
    3️⃣ <strong>지능적 판단</strong> = 사서가 "이 책 필요해요?" 먼저 물어보는 것<br>
    4️⃣ <strong>여러 번 검색</strong> = 여러 책장을 둘러보며 관련 자료 모으기</p>
    <p>💡 이런 비유를 사용하면 학생들이 AI의 작동 원리를 직관적으로 이해할 수 있습니다!</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📤 1단계: 문서 업로드 및 전처리")
        st.info("""
        **PDF 파일을 시스템에 업로드합니다.**
        - 파일이 안전하게 임시 저장됩니다
        - File Search Store가 생성됩니다
        """)
        
        st.markdown("### ✂️ 2단계: 청킹(Chunking)")
        st.info("""
        **문서를 작은 조각(청크)으로 나눕니다.**
        - 각 청크는 약 500 토큰 크기입니다
        - 문맥 유지를 위해 50 토큰씩 겹칩니다
        - 이렇게 하면 긴 문서도 효율적으로 처리됩니다
        """)
        
        st.markdown("### 🧮 3단계: 임베딩(Embedding)")
        st.info("""
        **각 청크를 숫자 벡터로 변환합니다.**
        - AI가 이해할 수 있는 형태로 변환
        - 의미적으로 비슷한 내용은 비슷한 벡터값을 가집니다
        - 이것이 AI가 "의미"를 이해하는 방법입니다!
        """)
    
    with col2:
        st.markdown("### 📊 4단계: 인덱싱(Indexing)")
        st.info("""
        **임베딩된 벡터를 검색 가능한 DB에 저장합니다.**
        - 빠른 검색을 위한 색인 생성
        - 벡터 데이터베이스에 저장
        """)
        
        st.markdown("### 🔎 5단계: 의미 검색(Semantic Search)")
        st.info("""
        **질문이 들어오면 관련된 청크를 찾습니다.**
        - 질문도 벡터로 변환합니다
        - 가장 유사한 벡터를 가진 청크를 찾습니다
        - 키워드가 아닌 "의미"로 검색합니다!
        """)
        
        st.markdown("### 💡 6단계: 답변 생성")
        st.info("""
        **찾은 정보를 바탕으로 답변을 생성합니다.**
        - 관련 청크들을 컨텍스트로 제공
        - Gemini 모델이 자연스러운 답변 생성
        - 출처(어느 청크에서 왔는지)도 함께 제공
        """)
    
    st.markdown("""
    <div class="teacher-tip">
    <h4>💡 교육 팁</h4>
    <p>이 과정은 학생들에게 "AI가 어떻게 정보를 처리하는가"를 가르칠 때 유용합니다. 
    특히 자연어 처리(NLP)와 검색 증강 생성(RAG)의 개념을 설명하는 데 활용하세요!</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # 기존 RAG vs Gemini File Search 비교
    st.markdown("## 🆚 기존 RAG vs Gemini File Search")
    
    col_compare1, col_compare2 = st.columns(2)
    
    with col_compare1:
        st.markdown("""
        ### 🔧 기존 RAG (직접 구현)
        """)
        st.markdown("""
        <div class="citation-card">
        <h4>⚙️ 개발자가 직접 관리해야 할 것들</h4>
        <p><strong>1. 문서 처리</strong></p>
        <p>• PDF 파싱 라이브러리 선택 및 구현<br>
        • 텍스트 추출 오류 처리<br>
        • 이미지/표 등 복잡한 레이아웃 처리</p>
        
        <p><strong>2. 청킹 전략</strong></p>
        <p>• 청크 크기 결정 (토큰 수, 문단 단위 등)<br>
        • 오버랩 크기 설정<br>
        • 문맥 경계 처리 로직 구현</p>
        
        <p><strong>3. 임베딩 모델</strong></p>
        <p>• 임베딩 모델 선택 (OpenAI, Cohere, HuggingFace 등)<br>
        • API 키 관리 및 비용 최적화<br>
        • 배치 처리 구현</p>
        
        <p><strong>4. 벡터 데이터베이스</strong></p>
        <p>• DB 선택 (Pinecone, Weaviate, ChromaDB 등)<br>
        • 인프라 설정 및 유지보수<br>
        • 인덱스 최적화</p>
        
        <p><strong>5. 검색 로직</strong></p>
        <p>• 유사도 계산 알고리즘 구현<br>
        • Top-K 선택 및 Re-ranking<br>
        • 하이브리드 검색 (키워드 + 의미) 구현</p>
        
        <p><strong>6. 프롬프트 엔지니어링</strong></p>
        <p>• 컨텍스트 주입 방식 설계<br>
        • 토큰 제한 관리<br>
        • 출처 추적 로직 구현</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.error("❌ **단점**")
        st.markdown("""
        - 📝 **높은 코드 복잡도**: 수백 줄의 코드 작성 필요
        - 💰 **비용 관리**: 여러 서비스의 API 비용 추적
        - 🔧 **유지보수 부담**: 각 컴포넌트 업데이트 및 호환성 관리
        - 🐛 **디버깅 어려움**: 여러 단계에서 발생하는 오류 추적
        - ⏰ **개발 시간**: 초기 구현에 수주~수개월 소요
        - 🎯 **최적화**: 성능 튜닝을 위한 전문 지식 필요
        """)
        
    with col_compare2:
        st.markdown("""
        ### ✨ Gemini File Search (통합 솔루션)
        """)
        st.markdown("""
        <div class="citation-card" style="background-color: #f0fdf4; border-left: 4px solid #10b981;">
        <h4>🎁 Google이 모두 처리해주는 것들</h4>
        <p><strong>1. 문서 처리 - 자동</strong></p>
        <p>✅ 다양한 파일 형식 자동 지원<br>
        ✅ 복잡한 레이아웃 자동 처리<br>
        ✅ OCR 및 이미지 인식</p>
        
        <p><strong>2. 청킹 전략 - 최적화됨</strong></p>
        <p>✅ 자동 최적 청킹<br>
        ✅ 설정 가능한 파라미터 제공<br>
        ✅ 문맥 유지 보장</p>
        
        <p><strong>3. 임베딩 모델 - 통합</strong></p>
        <p>✅ 최신 Google 임베딩 모델 사용<br>
        ✅ 단일 API 키로 관리<br>
        ✅ 자동 배치 처리</p>
        
        <p><strong>4. 벡터 데이터베이스 - 관리 불필요</strong></p>
        <p>✅ Google 인프라에서 자동 관리<br>
        ✅ 자동 스케일링<br>
        ✅ 최적화된 인덱싱</p>
        
        <p><strong>5. 검색 로직 - 지능적</strong></p>
        <p>✅ 고도화된 검색 알고리즘<br>
        ✅ 자동 Re-ranking<br>
        ✅ 최적의 결과 반환</p>
        
        <p><strong>6. 통합 답변 생성</strong></p>
        <p>✅ Gemini 모델과 네이티브 통합<br>
        ✅ 자동 출처 추적 (Grounding Metadata)<br>
        ✅ 컨텍스트 자동 관리</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.success("✅ **장점**")
        st.markdown("""
        - 🚀 **빠른 구현**: 10줄의 코드로 완성
        - 💰 **비용 효율**: 단일 API, 투명한 가격
        - 🔧 **유지보수 제로**: Google이 모든 것을 관리
        - 🐛 **안정적**: 검증된 엔터프라이즈급 솔루션
        - ⏰ **즉시 사용**: 몇 분 만에 프로덕션 준비
        - 🎯 **자동 최적화**: 지속적인 성능 개선
        """)
    
    st.divider()
    
    # 코드 비교
    st.markdown("### 💻 코드 비교")
    
    tab_code1, tab_code2 = st.tabs(["🔧 기존 RAG (예시)", "✨ Gemini File Search"])
    
    with tab_code1:
        st.markdown("**기존 RAG 구현 (약 150줄 이상)**")
        st.code("""
# 1. 필요한 라이브러리들
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Pinecone
from langchain.llms import OpenAI
from langchain.chains import RetrievalQA
import pinecone

# 2. PDF 로드 및 텍스트 추출
loader = PyPDFLoader("document.pdf")
documents = loader.load()

# 3. 텍스트 청킹
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
    length_function=len,
)
chunks = text_splitter.split_documents(documents)

# 4. 임베딩 생성
embeddings = OpenAIEmbeddings(openai_api_key="YOUR_OPENAI_KEY")

# 5. Pinecone 초기화
pinecone.init(
    api_key="YOUR_PINECONE_KEY",
    environment="YOUR_ENV"
)
index_name = "document-index"

# 6. 벡터 스토어 생성
vectorstore = Pinecone.from_documents(
    chunks,
    embeddings,
    index_name=index_name
)

# 7. 검색 체인 구성
llm = OpenAI(temperature=0, openai_api_key="YOUR_OPENAI_KEY")
qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
    return_source_documents=True
)

# 8. 질문하기
result = qa_chain({"query": "핵심 개념은 무엇인가요?"})
answer = result['result']
sources = result['source_documents']

# + 에러 처리, 로깅, 비용 추적, 성능 최적화 등 추가 코드 필요...
""", language="python")
        
        st.warning("⚠️ **추가로 필요한 것들**: API 키 3개 이상, 벡터 DB 서버 설정, 의존성 관리, 에러 처리, 비용 모니터링...")
    
    with tab_code2:
        st.markdown("**Gemini File Search (약 30줄)**")
        st.code("""
from google import genai
from google.genai import types

# 1. 클라이언트 초기화
client = genai.Client(api_key="YOUR_GEMINI_KEY")

# 2. File Search Store 생성
store = client.file_search_stores.create(
    config={'display_name': 'my-store'}
)

# 3. 파일 업로드 및 인덱싱 (자동으로 청킹, 임베딩, 인덱싱 완료!)
operation = client.file_search_stores.upload_to_file_search_store(
    file='document.pdf',
    file_search_store_name=store.name,
    config={'display_name': 'my-doc'}
)

# 4. 완료 대기
while not operation.done:
    time.sleep(2)
    operation = client.operations.get(operation)

# 5. 질문하기 (검색 + 답변 생성 + 출처 자동 포함!)
response = client.models.generate_content(
    model="gemini-2.5-flash",  # File Search 지원 모델
    contents="핵심 개념은 무엇인가요?",
    config=types.GenerateContentConfig(
        tools=[
            types.Tool(
                file_search=types.FileSearch(
                    file_search_store_names=[store.name]
                )
            )
        ]
    )
)

# 6. 답변 및 출처 확인
answer = response.text
sources = response.candidates[0].grounding_metadata.grounding_chunks

# 끝! 모든 것이 자동으로 처리됩니다 ✨
""", language="python")
        
        st.success("✅ **모든 것이 포함**: 단일 API 키, 자동 인프라, 자동 최적화, 출처 자동 추적!")
    
    st.divider()
    
    # 비용 비교
    st.markdown("### 💰 비용 비교")
    
    col_cost1, col_cost2 = st.columns(2)
    
    with col_cost1:
        st.markdown("#### 기존 RAG 월 비용 예시")
        st.code("""
OpenAI Embeddings: $30-50
Pinecone Vector DB: $70-100
OpenAI GPT API: $50-100
개발자 시간: $수천
─────────────────────────
총계: $150-250 + 개발 비용
""")
    
    with col_cost2:
        st.markdown("#### Gemini File Search 비용")
        st.code("""
임베딩: $0.15/1M 토큰
저장: 무료
쿼리 임베딩: 무료
Gemini API: 기존 Gemini 가격
─────────────────────────
총계: 매우 저렴 + 개발 시간 절감
""")
    
    st.info("💡 **결론**: Gemini File Search는 비용도 저렴하고 개발 시간도 획기적으로 단축됩니다!")
    
    st.divider()
    
    st.markdown("""
    <div class="teacher-tip">
    <h4>🎓 교육에서의 활용</h4>
    <p><strong>학생들에게 가르칠 때:</strong></p>
    <p>• 기존 RAG로 "각 컴포넌트의 역할"을 설명하세요<br>
    • Gemini File Search로 "실제 사용법"을 보여주세요<br>
    • 이를 통해 "이론과 실습"을 모두 다룰 수 있습니다!</p>
    <p><strong>실무 프로젝트에서는:</strong> Gemini File Search를 사용하여 빠르게 구현하고, 필요시에만 커스텀 RAG를 고려하세요.</p>
    </div>
    """, unsafe_allow_html=True)

with tab1:
    # --- 3. 사이드바 (API 키 입력 및 파일 업로드) ---
    col_main1, col_main2 = st.columns([2, 1])
    
    with col_main2:
        st.markdown("### ⚙️ 설정")

    # API 키 입력 필드
    api_key = st.text_input(
        "Google API Key",
        type="password",
        placeholder="API 키를 입력하세요",
        help="[여기서 API 키 받기](https://aistudio.google.com/app/apikey)"
    )

    st.divider()

    # 파일 업로더
    uploaded_file = st.file_uploader(
        "📄 수업 자료 업로드 (PDF)",
        type=["pdf"],
        help="분석할 PDF 수업 자료를 업로드하세요."
    )

    # 모델 선택
    model_name = st.selectbox(
        "🤖 Gemini 모델 (File Search 지원)",
        ["gemini-2.5-flash", "gemini-2.5-pro"],
        index=0,
        help="File Search 기능은 Gemini 2.5 모델에서만 지원됩니다."
    )
    
    st.divider()
    
    # 교육자 특화 빠른 질문 템플릿
    st.markdown("### 🎯 빠른 질문 템플릿")
    quick_questions = {
        "핵심 개념": "이 자료의 핵심 개념 3가지를 추출하고, 각 개념이 어느 페이지에 나오는지 알려주세요.",
        "학습 목표": "이 자료로 수업할 때 적합한 학습 목표 5개를 제안해주세요.",
        "예제 문제": "이 내용을 바탕으로 학생들의 이해도를 확인할 수 있는 문제 3개를 만들어주세요.",
        "요약": "학생들에게 제공할 1페이지 분량의 요약본을 작성해주세요.",
        "토론 질문": "이 주제로 학생들과 토론할 수 있는 질문 3개를 제안해주세요.",
        "사전 학습": "학생들이 이 자료를 학습하기 전에 알아야 할 선수 지식은 무엇인가요?"
    }
    
    # 빠른 질문 버튼들
    for label, question in quick_questions.items():
        if st.button(f"🔹 {label}", use_container_width=True):
            st.session_state.quick_question = question

    # --- 4. 세션 상태 초기화 ---
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "file_search_store_name" not in st.session_state:
        st.session_state.file_search_store_name = None
    if "last_uploaded_file" not in st.session_state:
        st.session_state.last_uploaded_file = None
    if "client" not in st.session_state:
        st.session_state.client = None
    if "quick_question" not in st.session_state:
        st.session_state.quick_question = None
    if "processing_steps" not in st.session_state:
        st.session_state.processing_steps = []

    # --- 5. API 키 확인 및 클라이언트 초기화 ---
    if api_key and not st.session_state.client:
        with col_main2:
            try:
                st.session_state.client = genai.Client(api_key=api_key)
                st.success("✅ API 키 인증 성공!")
            except Exception as e:
                st.error(f"❌ API 키 인증 실패: {e}")

    # --- 6. 파일 업로드 및 File Search Store 처리 (시각화 포함) ---
    with col_main1:
        if uploaded_file and st.session_state.client:
            # 동일한 파일이 다시 업로드되지 않았는지 확인
            if st.session_state.last_uploaded_file != uploaded_file.name:
                # st.status를 사용하여 깔끔하게 진행 상태 표시
                with st.status("🚀 파일을 분석하고 있습니다...", expanded=True) as status:
                    try:
                        # 1단계: 파일 업로드
                        st.write("📤 파일을 임시 저장소에 업로드 중...")
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            tmp_file_path = tmp_file.name
                        time.sleep(0.5)

                        # 2단계: Store 생성
                        st.write("🏗️ 전용 검색 저장소(File Search Store) 생성 중...")
                        safe_store_name = f"store_{int(time.time())}"
                        file_search_store = st.session_state.client.file_search_stores.create(
                            config={'display_name': safe_store_name}
                        )
                        time.sleep(0.5)

                        # 3단계: 업로드 및 인덱싱
                        st.write("✂️ 문서를 분석하고 색인을 생성 중... (이 과정은 몇 초 걸릴 수 있습니다)")
                        safe_file_name = re.sub(r'[^\x00-\x7F]+', '', uploaded_file.name)
                        if not safe_file_name or safe_file_name.strip() == '':
                            safe_file_name = f"document_{int(time.time())}.pdf"
                        
                        operation = st.session_state.client.file_search_stores.upload_to_file_search_store(
                            file=tmp_file_path,
                            file_search_store_name=file_search_store.name,
                            config={
                                'display_name': safe_file_name,
                                'chunking_config': {
                                    'white_space_config': {
                                        'max_tokens_per_chunk': 500,
                                        'max_overlap_tokens': 50
                                    }
                                }
                            }
                        )
                        
                        # 완료 대기
                        while not operation.done:
                            time.sleep(1)
                            operation = st.session_state.client.operations.get(operation)
                        
                        # 세션에 저장
                        st.session_state.file_search_store_name = file_search_store.name
                        st.session_state.last_uploaded_file = uploaded_file.name
                        st.session_state.messages = []
                        
                        status.update(label="✅ 파일 분석 완료! 이제 질문할 수 있습니다.", state="complete", expanded=False)
                        st.balloons()

                    except Exception as e:
                        status.update(label="❌ 오류 발생", state="error")
                        st.error(f"파일 처리 중 오류가 발생했습니다: {e}")
                    finally:
                        if 'tmp_file_path' in locals():
                            os.unlink(tmp_file_path)

    # --- 7. 채팅 인터페이스 ---
    with col_main1:
        st.markdown("### 💬 수업 자료 분석 대화")
        
        if not st.session_state.file_search_store_name:
            st.info("👈 왼쪽에서 PDF 파일을 업로드하고 API 키를 입력해주세요.")
        else:
            st.success(f"📄 현재 분석 중인 자료: **{st.session_state.last_uploaded_file}**")

        # 이전 대화 내용 출력
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                # 출처가 있는 경우 확장기(expander)로 표시
                if "citations" in message and message["citations"]:
                    with st.expander("📚 참조한 출처 (근거) 확인하기", expanded=False):
                        st.markdown(message["citations"], unsafe_allow_html=True)
                # 검색 과정이 있는 경우 표시 (이제는 간소화되었으므로 제거하거나 간단히 표시 가능)
                # 여기서는 이전 기록 호환성을 위해 남겨두되, 새로 생성되는 메시지에는 간단한 정보만 담길 예정

        # 사용자 질문 입력
        user_input = st.chat_input("💭 이 수업 자료에 대해 질문하세요... (예: 핵심 개념은 무엇인가요?)")

        # 처리할 질문 결정 (직접 입력 vs 빠른 질문)
        prompt = user_input

        # 빠른 질문이 대기 중인 경우 (버튼 클릭 시)
        if not prompt and st.session_state.quick_question and st.session_state.file_search_store_name:
            prompt = st.session_state.quick_question
            st.session_state.quick_question = None  # 사용 후 초기화
        
        if prompt:
            # 필수 조건 확인
            if not api_key:
                st.warning("⚠️ 왼쪽에 Google API Key를 입력해주세요.")
                st.stop()

            if not st.session_state.file_search_store_name:
                st.warning("⚠️ 먼저 PDF 파일을 업로드해주세요.")
                st.stop()

            # 사용자 메시지 표시 및 저장
            st.chat_message("user").markdown(prompt)
            st.session_state.messages.append({"role": "user", "content": prompt})

            # 어시스턴트 (Gemini) 응답 처리
            with st.chat_message("assistant"):
                try:
                    # 검색 및 답변 생성 (간소화된 UI)
                    with st.status("🔍 문서를 검색하고 답변을 생성 중입니다...", expanded=True) as status:
                        
                        # RAG를 위한 시스템 프롬프트
                        full_prompt = f"""
                        당신은 교육자를 돕는 AI 어시스턴트입니다.
                        업로드된 수업 자료를 바탕으로 다음 질문에 답변해주세요.
                        
                        중요:
                        1. 답변은 명확하고 교육적으로 작성해주세요.
                        2. 가능한 한 구체적인 내용(예시, 숫자, 개념)을 포함하세요.
                        3. 정보의 출처를 자연스럽게 언급하세요 (예: "문서의 3장에 따르면...").
                        4. 학생들이 이해하기 쉽게 설명해주세요.

                        질문: {prompt}
                        """

                        st.write("🧠 질문을 분석하고 관련 내용을 찾고 있습니다...")
                        
                        # Gemini 모델 호출
                        response = st.session_state.client.models.generate_content(
                            model=model_name,
                            contents=full_prompt,
                            config=types.GenerateContentConfig(
                                tools=[
                                    types.Tool(
                                        file_search=types.FileSearch(
                                            file_search_store_names=[st.session_state.file_search_store_name]
                                        )
                                    )
                                ]
                            )
                        )

                        st.write("📝 답변을 작성하고 있습니다...")
                        answer_text = response.text
                        
                        status.update(label="✅ 답변 생성 완료!", state="complete", expanded=False)

                        # --- 출처(Grounding Metadata) 처리 로직 ---
                        citation_text = ""
                        
                        if response.candidates[0].grounding_metadata:
                            metadata = response.candidates[0].grounding_metadata

                            if metadata.grounding_chunks:
                                num_chunks = len(metadata.grounding_chunks)
                                citation_text += f"### 📚 참조된 문서 내용 ({num_chunks}개 청크)\n\n"
                                citation_text += "<div class='teacher-tip'><strong>💡 교육 활용:</strong> 학생들에게 이 출처들을 함께 제시하면 정보의 신뢰성을 높일 수 있습니다.</div>\n\n"
                                
                                for i, chunk in enumerate(metadata.grounding_chunks):
                                    if chunk.retrieved_context:
                                        title = chunk.retrieved_context.title or st.session_state.last_uploaded_file
                                        text_snippet = chunk.retrieved_context.text
                                        
                                        # 출처 카드
                                        display_text = (text_snippet[:300] + '...') if len(text_snippet) > 300 else text_snippet
                                        citation_text += f"""
                                        <div class="citation-card">
                                            <h4>📌 출처 {i+1}</h4>
                                            <p><strong>문서:</strong> {title}</p>
                                            <p><strong>내용:</strong></p>
                                            <p style="font-style: italic; background-color: white; padding: 10px; border-radius: 3px;">"{display_text.strip()}"</p>
                                            <p style="font-size: 0.9em; color: #666;">💡 이 내용을 수업 자료로 활용할 수 있습니다.</p>
                                        </div>
                                        """

                    # 답변 표시
                    st.markdown(answer_text)

                    # 출처가 있으면 확장기로 표시
                    if citation_text:
                        with st.expander("📚 참조한 출처 (근거) 상세 보기", expanded=False):
                            st.markdown(citation_text, unsafe_allow_html=True)

                    # 대화 기록 저장 (search_process 필드는 이제 사용하지 않으므로 빈 문자열 처리)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer_text,
                        "citations": citation_text,
                        "search_process": "" 
                    })

                except Exception as e:
                    st.error(f"❌ 답변 생성 중 오류가 발생했습니다: {e}")
                    st.exception(e)
