from fastapi import FastAPI, UploadFile, File, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
import os
import json
import io
from datetime import datetime

from api.services.document_converter import document_converter
from api.utils.word_generator import convert_markdown_to_word
from api.agents.requirements_agent_chunked import requirements_agent
from api.agents.effort_agent_chunked import effort_agent
from api.services.adjustment_parser import adjustment_parser

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure reports directory exists
REPORTS_DIR = os.path.join(os.path.dirname(__file__), '../reports')
os.makedirs(REPORTS_DIR, exist_ok=True)

@app.get("/api/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}

@app.post("/api/analyze")
async def analyze_requirements(document: UploadFile = File(...)):
    """第一阶段：需求分析"""
    start_time = datetime.now()
    
    try:
        if not document.filename.endswith(('.doc', '.docx')):
            raise HTTPException(status_code=400, detail="Only Word documents are supported")
            
        print(f"📄 Received file: {document.filename}")
        
        # Read file content
        content = await document.read()
        
        # 1. Convert Document
        print("🔄 Converting document...")
        conversion_result = await document_converter.convert_from_file(io.BytesIO(content))
        bidding_document = document_converter.clean_text(conversion_result['markdown'])
        
        # 2. Requirements Analysis
        print("📋 Analyzing requirements...")
        project_info = {
            "project_name": "生产MIS系统",
            "business_domain": "电力生产",
            "scale": "大型"
        }
        req_result = await requirements_agent.execute(bidding_document, project_info)
        requirements_report = req_result['result']
        
        duration = (datetime.now() - start_time).total_seconds()
        
        return {
            "success": True,
            "message": "Requirements analysis complete",
            "duration": duration,
            "data": {
                "requirements_report": requirements_report
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/refine-analysis")
async def refine_analysis(
    document: UploadFile = File(...),
    user_instruction: str = Body(..., embed=True)
):
    """人工调整需求分析"""
    start_time = datetime.now()
    
    try:
        if not document.filename.endswith(('.doc', '.docx')):
            raise HTTPException(status_code=400, detail="Only Word documents are supported")
            
        print(f"📝 [Refine Analysis] Received adjustment instruction")
        print(f"   Instruction: {user_instruction}")
        
        # 1. 读取文档
        content = await document.read()
        print("🔄 Converting document...")
        conversion_result = await document_converter.convert_from_file(io.BytesIO(content))
        bidding_document = document_converter.clean_text(conversion_result['markdown'])
        
        # 2. 解析用户调整指令
        print("🔍 Parsing user adjustments...")
        adjustments = await adjustment_parser.parse(user_instruction)
        
        if adjustments.get('error'):
            return {
                "success": False,
                "message": adjustments['error']
            }
        
        # 3. 重新执行需求分析（带调整参数）
        print("📋 Re-analyzing requirements with adjustments...")
        project_info = {
            "project_name": "生产MIS系统",
            "business_domain": "电力生产",
            "scale": "大型"
        }
        req_result = await requirements_agent.execute(
            bidding_document, 
            project_info,
            adjustments=adjustments
        )
        new_report = req_result['result']
        
        duration = (datetime.now() - start_time).total_seconds()
        
        return {
            "success": True,
            "message": "Analysis refined successfully",
            "duration": duration,
            "data": {
                "requirements_report": new_report
            },
            "extracted_adjustments": adjustments.get('adjustments', [])
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/estimate")
async def estimate_effort(requirements_report: dict = Body(...)):
    """第二阶段：工作量评估"""
    start_time = datetime.now()
    
    try:
        print("📊 Estimating effort...")
        effort_result = await effort_agent.execute(requirements_report)
        effort_report = effort_result['result']
        
        # Save Results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON
        json_path = os.path.join(REPORTS_DIR, f"result_{timestamp}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "requirements": requirements_report,
                "effort": effort_report
            }, f, ensure_ascii=False, indent=2)
            
        # Generate Word
        print("📝 Generating Word report...")
        word_buffer = convert_markdown_to_word(effort_report.get('report_markdown', ''))
        
        # Save Word
        docx_filename = f"report_{timestamp}.docx"
        docx_path = os.path.join(REPORTS_DIR, docx_filename)
        with open(docx_path, 'wb') as f:
            f.write(word_buffer.getvalue())
            
        duration = (datetime.now() - start_time).total_seconds()
        
        return {
            "success": True,
            "message": "Effort estimation complete",
            "duration": duration,
            "data": {
                "effort_estimation": effort_report
            },
            "download": {
                "filename": docx_filename,
                "url": f"/api/download/{docx_filename}"
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/evaluate")
async def evaluate(document: UploadFile = File(...)):
    start_time = datetime.now()
    
    try:
        if not document.filename.endswith(('.doc', '.docx')):
            raise HTTPException(status_code=400, detail="Only Word documents are supported")
            
        print(f"📄 Received file: {document.filename}")
        
        # Read file content
        content = await document.read()
        
        # 1. Convert Document
        print("🔄 Converting document...")
        conversion_result = await document_converter.convert_from_file(io.BytesIO(content))
        bidding_document = document_converter.clean_text(conversion_result['markdown'])
        
        # 2. Requirements Analysis
        print("📋 Analyzing requirements...")
        project_info = {
            "project_name": "生产MIS系统",
            "business_domain": "电力生产",
            "scale": "大型"
        }
        req_result = await requirements_agent.execute(bidding_document, project_info)
        requirements_report = req_result['result']
        
        # 3. Effort Estimation
        print("📊 Estimating effort...")
        effort_result = await effort_agent.execute(requirements_report)
        effort_report = effort_result['result']
        
        # 4. Save Results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON
        json_path = os.path.join(REPORTS_DIR, f"result_{timestamp}.json")
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "requirements": requirements_report,
                "effort": effort_report
            }, f, ensure_ascii=False, indent=2)
            
        # Generate Word
        print("📝 Generating Word report...")
        word_buffer = convert_markdown_to_word(effort_report.get('report_markdown', ''))
        
        # Save Word
        docx_filename = f"report_{timestamp}.docx"
        docx_path = os.path.join(REPORTS_DIR, docx_filename)
        with open(docx_path, 'wb') as f:
            f.write(word_buffer.getvalue())
            
        duration = (datetime.now() - start_time).total_seconds()
        
        return {
            "success": True,
            "message": "Evaluation complete",
            "duration": duration,
            "data": {
                "requirements_report": requirements_report,
                "effort_estimation": effort_report
            },
            "download": {
                "filename": docx_filename,
                "url": f"/api/download/{docx_filename}"
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/adjust")
async def adjust(
    feedback: str = Body(..., embed=True),
    currentEstimation: dict = Body(..., embed=True),
    requirementsReport: dict = Body(..., embed=True)
):
    try:
        print(f"📝 Received feedback: {feedback}")
        
        # 1. Parse Feedback
        feedback_result = await feedback_parser.parse(feedback, currentEstimation)
        
        # 2. Adjust Parameters
        adjusted_params = estimation_adjuster.adjust_parameters(feedback_result, currentEstimation)
        
        # 3. Re-estimate
        effort_result = await effort_agent.execute(requirementsReport, adjusted_params)
        effort_report = effort_result['result']
        
        # 4. Generate Word
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_adj")
        word_buffer = convert_markdown_to_word(effort_report.get('report_markdown', ''))
        
        docx_filename = f"report_{timestamp}.docx"
        docx_path = os.path.join(REPORTS_DIR, docx_filename)
        with open(docx_path, 'wb') as f:
            f.write(word_buffer.getvalue())
            
        return {
            "success": True,
            "data": {
                "effort_estimation": effort_report
            },
            "adjustment": adjusted_params,
            "download": {
                "filename": docx_filename,
                "url": f"/api/download/{docx_filename}"
            }
        }
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download/{filename}")
async def download_file(filename: str):
    file_path = os.path.join(REPORTS_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, filename=filename)
    raise HTTPException(status_code=404, detail="File not found")

import io

# Mount static files
# Note: In Vercel, this might be handled differently, but for local dev this is fine
if os.path.exists("public"):
    app.mount("/", StaticFiles(directory="public", html=True), name="public")
