# -*- coding: utf-8 -*-
"""
=============================================================================
模組名稱 (Module Name): app.py
功能說明 (Description): Flask 應用程式的主要進入點，負責初始化應用程式、註冊路由、設定資料庫連線、以及整合身分驗證與 AI 模組。
執行語法 (Usage): python app.py
版本資訊 (Version): V2.0
更新日期 (Date): 2026-01-13
維護團隊 (Maintainer): Math AI Project Team
=============================================================================
"""
# app.py
import pandas as pd
import re
from sqlalchemy.orm import aliased
import sys
import os
import time

# Windows 主控台常為 cp950：請求流程中的 log 若含 emoji 會 UnicodeEncodeError
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# =========================================================
# [新增] 強制路徑修正：解決 No module named 'core'
# 這段程式碼必須放在所有 'from core ...' 之前
# =========================================================
# 取得 app.py 所在的絕對路徑 (即專案根目錄)
basedir = os.path.abspath(os.path.dirname(__file__))

# 如果這個路徑不在 Python 的搜尋清單中，將其插入到第一順位
if basedir not in sys.path:
    sys.path.insert(0, basedir)

# 確認 core 資料夾路徑也被加入 (雙重保險)
core_dir = os.path.join(basedir, 'core')
if os.path.exists(core_dir) and basedir not in sys.path:
     sys.path.insert(0, basedir)
# =========================================================
from dotenv import load_dotenv

# 載入 .env 檔案中的環境變數；.env 是 AI 後台儲存 Key 的位置，必須優先於繼承自 Windows 的舊值
load_dotenv(os.path.join(basedir, '.env'), override=True)

import matplotlib
matplotlib.use('Agg') # Use non-interactive backend
from matplotlib import font_manager
import matplotlib.pyplot as plt

import logging
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, abort, g, jsonify
from werkzeug.utils import safe_join
from sqlalchemy import inspect, Table, MetaData, text, func
from sqlalchemy.exc import IntegrityError
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, AnonymousUserMixin

# 設定日誌記錄器
logger = logging.getLogger(__name__)
from werkzeug.security import generate_password_hash, check_password_hash
from core.routes import core_bp
from core.ai_analyzer import configure_gemini
from core.ai_wrapper import resolve_gemini_api_key, mask_api_key, sanitize_secret_text
from core.prompts.bootstrap_templates import bootstrap_prompt_templates
from core.session_safety import (
    estimate_session_cookie_size,
    trim_session_for_cookie_limit,
    trim_session_to_keep_keys,
)
from core.database_runtime import install_sqlite_connection_hardening
from config import Config
from models import (
    Class,
    ClassStudent,
    Progress,
    SkillCurriculum,
    SkillInfo,
    SkillPrerequisites,
    User,
    db,
    init_db,
)
from core.utils import get_all_active_skills

def _prepare_skill_data_from_record(record):
    """從字典記錄中準備並清理 SkillInfo 的資料。"""
    skill_id = str(record['skill_id']).strip()
    return {
        'skill_id': skill_id,
        'skill_en_name': record.get('skill_en_name'),
        'skill_ch_name': record.get('skill_ch_name'),
        'category': record.get('category'),
        'description': record.get('description'),
        'input_type': record.get('input_type', 'text'),
        'gemini_prompt': record.get('gemini_prompt'),
        'consecutive_correct_required': int(record.get('consecutive_correct_required', 10)),
        'is_active': str(record.get('is_active', 'true')).lower() == 'true',
        'order_index': int(record.get('order_index', 999))
    }

login_manager = LoginManager()
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def create_app(*, production: bool | None = None):
    if production is None:
        production = str(os.environ.get("MATHPROJECT_ENV") or "").strip().lower() == "production"
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # --- Matplotlib Font Settings for Chinese Characters ---
    # This is a common path for Windows. If deploying on another OS, this path might need to be changed.
    try:
        font_path = 'C:/Windows/Fonts/msjhl.ttc'
        if os.path.exists(font_path):
            font_manager.fontManager.addfont(font_path)
            available_fonts = {f.name for f in font_manager.fontManager.ttflist}
            if 'Microsoft JhengHei' in available_fonts:
                plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei', 'DejaVu Sans']
            elif 'Microsoft JhengHei UI' in available_fonts:
                plt.rcParams['font.sans-serif'] = ['Microsoft JhengHei UI', 'DejaVu Sans']
            else:
                plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
        else:
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False  # Fix for displaying the minus sign
    except Exception as e:
        app.logger.warning(f"Could not set Chinese font: {e}")
    # --- End Font Settings ---

    # 載入設定
    app.config.update(
        SQLALCHEMY_DATABASE_URI=Config.SQLALCHEMY_DATABASE_URI,
        SQLALCHEMY_TRACK_MODIFICATIONS=Config.SQLALCHEMY_TRACK_MODIFICATIONS,
        SECRET_KEY=Config.resolve_secret_key(production=production),
        GEMINI_API_KEY=Config.GEMINI_API_KEY,
        GEMINI_MODEL_NAME=Config.GEMINI_MODEL_NAME,
        ENABLE_VISION_OCR_FALLBACK=getattr(Config, "ENABLE_VISION_OCR_FALLBACK", False),
        CHAPTER_GENERATED_ASSESSMENT=Config.CHAPTER_GENERATED_ASSESSMENT,
        GENCODE_V3_PUBLISH_PROJECT_ROOT=getattr(Config, "GENCODE_V3_PUBLISH_PROJECT_ROOT", None),
        GENCODE_V3_PUBLISH_STAGING_ROOT=getattr(Config, "GENCODE_V3_PUBLISH_STAGING_ROOT", None)
        ,SQLALCHEMY_ENGINE_OPTIONS={
            "connect_args": {"timeout": 30}  # 增加等待解鎖的時間到 30 秒
        }
    )
    app.config.update(
        DEBUG=False if production else app.config.get("DEBUG", False),
        MATHPROJECT_ENV="production" if production else "development",
        ADAPTIVE_CHAPTER1_ENABLED=production and os.environ.get("MATHPROJECT_ADAPTIVE_CHAPTER1")=="1",
        JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED=production and os.environ.get("MATHPROJECT_JUNIOR_REVIEWED_WRITE")=="1",
        JUNIOR_REVIEWED_PRODUCTION_READ_ENABLED=production and os.environ.get("MATHPROJECT_JUNIOR_REVIEWED_READ")=="1",
        JUNIOR_FRESH_HUMAN_REVIEW_ENABLED=production and os.environ.get("MATHPROJECT_JUNIOR_FRESH_HUMAN_REVIEW")=="1",
        JUNIOR_REVIEWED_POLICY_PATH=os.environ.get("MATHPROJECT_JUNIOR_REVIEW_POLICY_PATH"),
    )

    # 只有在真的要用 Gemini 時才檢查
    if app.config.get('AI_PROVIDER') == 'gemini' and not app.config.get('GEMINI_API_KEY'):
        raise ValueError("Gemini 模式請設定 GEMINI_API_KEY 環境變數！")

    # 初始化擴充套件
    db.init_app(app)
    login_manager.init_app(app)

    @app.before_request
    def _start_request_timer():
        g._request_started_at = time.perf_counter()

    @app.after_request
    def _log_slow_request(response):
        started_at = getattr(g, "_request_started_at", None)
        if started_at is not None:
            elapsed_ms = (time.perf_counter() - started_at) * 1000.0
            try:
                threshold_ms = float(os.environ.get("SLOW_REQUEST_THRESHOLD_MS", "2000"))
            except (TypeError, ValueError):
                threshold_ms = 2000.0
            if elapsed_ms >= threshold_ms:
                app.logger.warning(
                    "Slow request method=%s path=%s status=%s elapsed_ms=%.1f",
                    request.method,
                    request.path,
                    response.status_code,
                    elapsed_ms,
                )
        return response

    @app.teardown_request
    def _log_uncaught_request_exception(exc):
        if exc is not None:
            app.logger.error(
                "Uncaught HTTP exception method=%s path=%s type=%s",
                request.method,
                request.path,
                type(exc).__name__,
                exc_info=(type(exc), exc, exc.__traceback__),
            )

    @app.after_request
    def keep_session_cookie_small(response):
        before, removed = trim_session_for_cookie_limit(logger=app.logger)
        size = estimate_session_cookie_size(app)
        if before > 3500 or size > 3500:
            app.logger.warning(
                "Session cookie safety check: before=%s after=%s removed=%s path=%s",
                before,
                size,
                ",".join(removed) if removed else "-",
                request.path,
            )
        return response

    # 註冊藍圖
    from core.routes import practice_bp, live_show_bp # 導入新的 blueprint
    # 修改：移除 url_prefix，讓 API 路由可以直接使用 /api/skills/...
    # 而 admin 頁面路由已經在 routes.py 中定義為 /admin/...
    app.register_blueprint(core_bp)
    app.register_blueprint(practice_bp) # 註冊練習用的 blueprint，沒有前綴
    app.register_blueprint(live_show_bp) # 註冊科展展演用的 blueprint

    def _is_private_reviewed_asset():
        from core.question_image_assets import is_reviewed_b4_private_asset

        return request.endpoint == "static" and is_reviewed_b4_private_asset(
            (request.view_args or {}).get("filename", "")
        )

    @app.before_request
    def _private_b4_assets_require_login():
        if _is_private_reviewed_asset():
            from core.guest_demo import is_guest_demo

            if not current_user.is_authenticated or is_guest_demo():
                abort(404)

    @app.after_request
    def _private_b4_assets_prevent_shared_cache(response):
        if _is_private_reviewed_asset():
            response.headers["Cache-Control"] = "private, no-store"
        return response

    from core.guest_demo import install_guest_demo
    install_guest_demo(app, db)

    from core.attempt_math_display import install_attempt_math_display
    install_attempt_math_display(app)

    @app.before_request
    def _question_api_auth_response():
        # The practice page can be viewed without a login, but its question API
        # requires one. Keep that boundary while returning JSON to fetch callers.
        from core.guest_demo import is_guest_demo

        if request.endpoint == "practice.next_question" and not current_user.is_authenticated and not is_guest_demo():
            return jsonify(error="authentication_required", message="請先登入後再練習。"), 401

    # [公開唯讀 Demo 模式] 註冊 demo blueprint：/demo, /demo/practice, /demo/teacher-overview
    # 全部使用固定假資料、無需登入、不提供任何寫入操作，與既有登入/教師權限邏輯完全獨立。
    from core.routes.demo import demo_bp
    app.register_blueprint(demo_bp)
    
    # [模擬學生 API] 註冊模擬學生 blueprint（本地開發用）
    try:
        from Simulated_student.sim_api import sim_bp
        app.register_blueprint(sim_bp)
    except ImportError:
        pass  # Simulated_student 套件未安裝時不影響主程式
    
    # [隱藏路由清單輸出] 暫時註解掉以減少干擾
    # print("--- 目前系統註冊的所有路由清單 ---")
    # print(app.url_map)

    # === 路由定義 ===
    # 將所有路由定義移至工廠函式內部

    @app.route('/')
    def home():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return redirect(url_for('login'))

    @app.route('/healthz')
    def healthz():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"status": "ok", "app": "alive", "database": "ok"}), 200
        except Exception:
            db.session.rollback()
            app.logger.exception("Health check database failure")
            return jsonify({"status": "unavailable", "app": "alive", "database": "error"}), 503
        finally:
            db.session.remove()

    @app.route('/uploads/question_assets/<path:filename>')
    def question_asset_file(filename):
        base_dir = os.path.join(app.root_path, 'uploads', 'question_assets')
        safe_path = safe_join(base_dir, filename)
        if not safe_path or not os.path.isfile(safe_path):
            abort(404)
        # The new junior teacher/student source figures stay private; older
        # asset routes remain unchanged. Production junior assets are disabled.
        from pathlib import Path
        target=Path(safe_path).resolve()
        junior_root=Path(base_dir).resolve()/"junior_high"/"kangxuan"
        if target.is_relative_to(junior_root):
            if not current_user.is_authenticated:abort(403)
            try:
                from core.junior_kangxuan_target import read_target_guard
                read_target_guard(app,db.engine.url.database)
            except (ValueError,RuntimeError):abort(404)
        return send_from_directory(base_dir, filename)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            
            user = db.session.query(User).filter_by(username=username).first()

            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                
                # 身分只採用資料庫帳號資料，不信任前端傳入的 role。
                if user.role == 'teacher' or user.is_admin:
                    return redirect(url_for('teacher_dashboard'))
                return redirect(url_for('dashboard'))
            flash('帳號或密碼錯誤', 'danger')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            role = request.form.get('role', 'student') # 獲取身分

            if len(password) < 4:
                flash('密碼至少 4 個字', 'warning')
                return redirect(url_for('register'))

            if db.session.query(User).filter_by(username=username).first():
                flash('帳號已存在', 'warning')
                return redirect(url_for('register'))

            new_user = User(
                username=username,
                password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
                role=role # 儲存身分
            )
            db.session.add(new_user)
            db.session.commit()
            flash(f'註冊成功！身分：{role}。請登入', 'success')
            return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('已登出', 'info')
        return redirect(url_for('login'))

    @app.route('/teacher_dashboard')
    @login_required
    def teacher_dashboard():
        if current_user.role != 'teacher' and not current_user.is_admin:
            flash('權限不足，無法存取教師頁面', 'warning')
            return redirect(url_for('dashboard'))

        classes_query = db.session.query(Class)
        if not current_user.is_admin:
            classes_query = classes_query.filter(Class.teacher_id == current_user.id)
        classes = classes_query.order_by(Class.created_at.desc()).all()

        student_count_query = (
            db.session.query(func.count(func.distinct(ClassStudent.student_id)))
            .join(Class, Class.id == ClassStudent.class_id)
        )
        if not current_user.is_admin:
            student_count_query = student_count_query.filter(Class.teacher_id == current_user.id)
        student_count = student_count_query.scalar() or 0

        return render_template(
            'teacher_dashboard.html',
            username=current_user.username,
            classes=[class_obj.to_dict() for class_obj in classes],
            class_count=len(classes),
            student_count=student_count,
        )

    from core.teacher_analysis_service import to_taipei_time
    app.add_template_filter(to_taipei_time, 'taipei_time')

    @app.route('/teacher/analysis')
    @login_required
    def teacher_analysis():
        from core.teacher_analysis_service import (
            build_analysis_page_context,
            parse_time_range,
            teacher_analysis_authorized,
        )

        if not teacher_analysis_authorized(current_user):
            flash('權限不足，無法存取教師頁面', 'warning')
            return redirect(url_for('dashboard'))

        time_range = parse_time_range(request.args.get('range'))
        ctx = build_analysis_page_context(
            current_user,
            class_id=request.args.get('class_id', type=int),
            student_id=request.args.get('student_id', type=int),
            volume=request.args.get('volume'),
            chapter=request.args.get('chapter'),
            skill_unit=request.args.get('skill_unit'),
            time_range=time_range,
            search=request.args.get('q', ''),
            sort=request.args.get('sort', 'seat'),
            order=request.args.get('order', 'asc'),
        )

        if ctx.get('error') == 'not_found':
            flash('找不到指定的班級或學生，或您沒有檢視權限。', 'warning')
            return redirect(url_for('teacher_analysis', range=time_range.key))

        ctx['username'] = current_user.username
        return render_template('teacher_analysis.html', **ctx)

    @app.route('/test_api_key', methods=["POST"])
    def test_api_key():
        from flask import request, jsonify, session
        import google.generativeai as genai

        data = request.get_json(silent=True) or {}
        submitted_key = str(data.get("api_key") or "").strip()
        api_key = submitted_key or resolve_gemini_api_key()[0]
        model_input = data.get("cloud_model") or data.get("model_id") or data.get("model")

        if not api_key:
            return jsonify({
                "success": False,
                "ok": False,
                "error_type": "api_key_empty",
                "message": "GEMINI_API_KEY or GOOGLE_API_KEY is not configured in the environment"
            }), 400

        try:
            from core.ai_settings import normalize_google_model_id
            model_name = normalize_google_model_id(model_input or Config.DEFAULT_CLOUD_MODEL)
        except ValueError as e:
            return jsonify({
                "success": False,
                "ok": False,
                "error_type": "unsupported_model",
                "message": str(e),
                "model": str(model_input or "")
            }), 400

        try:
            genai.configure(api_key=api_key)

            app.logger.info(f"[API KEY TEST] testing model: {model_name}")

            model = genai.GenerativeModel(model_name)
            # This is the credential validation boundary: construction alone is
            # insufficient because the SDK does not contact Google until here.
            _ = model.generate_content("1+1=?")

            if submitted_key:
                from core.env_secrets import update_gemini_api_key
                update_gemini_api_key(submitted_key)
                from core.ai_analyzer import invalidate_gemini_client_cache
                invalidate_gemini_client_cache()

            # 測試成功後存入 session
            session["AI_CLOUD_MODEL"] = model_name
            try:
                app_db = None
                from models import db as app_db
                from core.ai_settings import (
                    SETTING_AI_CLOUD_MODEL,
                    set_system_setting_value,
                )

                set_system_setting_value(SETTING_AI_CLOUD_MODEL, model_name, "Cloud Gemini model for cloud/hybrid runtime")
                app_db.session.commit()
            except Exception as save_error:
                if app_db is not None:
                    try:
                        app_db.session.rollback()
                    except Exception:
                        pass
                safe_save_err = sanitize_secret_text(repr(save_error), [api_key])
                app.logger.error(f"[API KEY TEST SAVE ERROR] model={model_name} err={safe_save_err}")
                return jsonify({
                    "success": False,
                    "message": "API key valid, but saving model setting failed",
                    "model": model_name
                }), 500

            return jsonify({
                "success": True,
                "ok": True,
                "message": (
                    "API key valid and saved to environment"
                    if submitted_key else "Existing environment API key is valid; no change made"
                ),
                "model": model_name
            })

        except Exception as e:
            safe_err = sanitize_secret_text(repr(e), [api_key])
            app.logger.error(f"[API KEY TEST ERROR] model={model_name} err={safe_err}")
            # The legacy SDK configure call is process-global. If validation of
            # a replacement failed, restore the currently saved credential.
            saved_key, _saved_source = resolve_gemini_api_key()
            if submitted_key and saved_key and saved_key != submitted_key:
                genai.configure(api_key=saved_key)

            raw_err = f"{type(e).__name__}: {sanitize_secret_text(str(e), [api_key])}"
            raw_err_lower = raw_err.lower()
            is_invalid_key = (
                "api_key_invalid" in raw_err_lower
                or "api key not valid" in raw_err_lower
                or "invalid api key" in raw_err_lower
            )
            is_permission_denied = "permission_denied" in raw_err_lower or "permission denied" in raw_err_lower
            is_quota_error = (
                "resource_exhausted" in raw_err_lower
                or "quota" in raw_err_lower
                or "429" in raw_err_lower
            )
            is_model_error = (
                "notfound" in raw_err_lower
                or "not found" in raw_err_lower
                or "404" in raw_err_lower
                or "is not supported for generatecontent" in raw_err_lower
            )
            if is_invalid_key:
                error_type, status, message = "api_key_invalid", 401, "Gemini API Key 無效或已撤銷。"
            elif is_permission_denied:
                error_type, status, message = "permission_denied", 403, "Gemini API 權限遭拒，請檢查專案與 API 權限。"
            elif is_quota_error:
                error_type, status, message = "quota_exceeded", 429, "Gemini API 配額不足或已達速率限制。"
            elif is_model_error:
                error_type, status, message = "model_not_found", 400, "指定的 Gemini 模型不存在或不可用。"
            else:
                error_type, status, message = "google_api_error", 502, "Gemini API 驗證失敗，請稍後再試。"
            return jsonify({
                "success": False,
                "ok": False,
                "error_type": error_type,
                "message": message,
                "model": model_name
            }), status

    @app.route('/debug/session_key_status')
    def debug_session_key_status():
        from flask import jsonify, session

        key = session.get("GEMINI_API_KEY")
        return jsonify({
            "has_key": bool(key),
            "key_len": len(key) if key else 0,
            "masked_key": mask_api_key(key)
        })

    @app.route("/debug/trim_session")
    def debug_trim_session():
        from flask import jsonify, request

        remote_addr = request.remote_addr or ""
        if remote_addr not in {"127.0.0.1", "::1", "localhost"}:
            return jsonify({"ok": False, "error": "localhost_only"}), 403

        result = trim_session_to_keep_keys()
        result["ok"] = True
        return jsonify(result)

    @app.route('/dashboard')
    @login_required
    def dashboard():
        def _clean_chapter_display(chapter_display):
            chapter_display = str(chapter_display or "")
            chapter_display = re.sub(r'^\?+', '', chapter_display).strip()
            return chapter_display

        # --- 修改點：允許教師訪問學生儀表板 ---
        # 原本會將教師重導向，現在註解掉此邏輯，讓教師可以查看學生介面。
        # if current_user.role == 'teacher':
        #     return redirect(url_for('teacher_dashboard'))

        # 取得學生已加入的班級
        enrolled_classes = current_user.enrolled_classes if current_user.is_authenticated and hasattr(current_user, 'enrolled_classes') else []

        view_mode = request.args.get('view', 'curriculum')
        volume = request.args.get('volume')
        chapter = request.args.get('chapter')

        from core.vocational_student_home import (
            build_vocational_home_context,
            is_vocational_student,
        )

        voc_student_home = is_vocational_student(current_user)
        hide_curriculum_switch = bool(voc_student_home)

        if voc_student_home and view_mode == 'curriculum' and not volume and not chapter:
            session['current_curriculum'] = 'vocational'
            home_ctx = build_vocational_home_context(current_user)
            return render_template(
                'vocational_student_home.html',
                **home_ctx,
                enrolled_classes=enrolled_classes,
            )

        curriculum = request.args.get('curriculum', 'vocational' if voc_student_home else 'junior_high')
        
        progress_records = db.session.query(Progress).filter_by(user_id=current_user.id).all()
        progress_dict = {
            p.skill_id: (p.skill_id, p.consecutive_correct, p.questions_solved, p.current_level)
            for p in progress_records
        }

        def _skill_card_metrics(skill_ids):
            from core.skill_card_mastery import build_skill_card_mastery

            return build_skill_card_mastery(
                student_id=current_user.id,
                skill_ids=skill_ids,
                current_streak_by_skill={
                    skill_id: values[1] for skill_id, values in progress_dict.items()
                },
            )
        
        def _show_skill_on_dashboard(skill_id):
            from core.skill_card_mastery import is_known_empty_shell_skill

            # /dashboard is student mode even when opened by a teacher or admin.
            return not is_known_empty_shell_skill(skill_id)

        if view_mode == 'curriculum':
            from core.utils import get_volumes_by_curriculum, get_chapters_by_curriculum_volume, get_skills_by_volume_chapter, textbook_skill_sort_key
            
            if curriculum:
                session['current_curriculum'] = curriculum

            if curriculum and volume and chapter:
                skills_raw = [
                    row for row in get_skills_by_volume_chapter(volume, chapter, curriculum)
                    if _show_skill_on_dashboard(row['skill_id'])
                ]
                if curriculum == "junior_high" and volume == "數學1上":
                    from core.junior_kangxuan_11_runtime import filter_replaced_dashboard_cards
                    skills_raw = filter_replaced_dashboard_cards(skills_raw, curriculum, volume, chapter)
                if curriculum == "vocational" and volume == "數學B4":
                    # Both rows historically displayed the same title. The V3 textbook bank uses
                    # RepeatedPermutation; preserve the old URL and records, not a second card.
                    prefix = "vh_數學B4_"
                    if any(row["skill_id"] == prefix + "RepeatedPermutation" for row in skills_raw):
                        skills_raw = [row for row in skills_raw
                                      if row["skill_id"] != prefix + "PermutationWithRepetition"]
                chapter_display = _clean_chapter_display(chapter)

                card_metrics = _skill_card_metrics([s['skill_id'] for s in skills_raw])

                math2_original_rows = {}
                if curriculum == "general" and volume == "數學2":
                    from core.fixed_textbook_practice import math2_classroom_links
                    from models import TextbookExample

                    for row in TextbookExample.query.filter_by(
                        source_curriculum="general", source_volume="數學2", source_chapter=chapter,
                    ).filter(TextbookExample.skill_id.in_(card_metrics)).all():
                        math2_original_rows.setdefault(row.skill_id, []).append(row)

                all_skills_with_progress = []
                for s in skills_raw:
                    prog = progress_dict.get(s['skill_id'], (s['skill_id'], 0, 0, 1))
                    mastery = card_metrics[s['skill_id']]
                    unit_review = {}
                    if ((curriculum, volume, chapter, s['skill_id']) ==
                            ("general", "數學2", "單元11 廣義角三角比與極坐標", "gh_ComprehensiveExercises")):
                        from core.general_high_practice_policy import math2_late_catalog_enabled

                        if math2_late_catalog_enabled():
                            # The legacy Skill ID is also used by the combinations unit.
                            # Keep its grading and history; point only this card to Unit 11.
                            unit_review = dict(
                                description="綜合練習廣義角的三角比、象限判斷，以及直角坐標與極坐標互換。",
                                progress_mode="reference_only",
                                unit_review_url=url_for("practice.chapter_self_practice", volume=volume, chapter=chapter),
                            )
                    all_skills_with_progress.append({
                        **s,
                        **mastery,
                        **unit_review,
                        'consecutive_correct': mastery['current_streak'],
                        'questions_solved': prog[2],
                        'current_level': prog[3],
                        'math2_original_count': len(math2_classroom_links(s['skill_id'], math2_original_rows[s['skill_id']]))
                            if s['skill_id'] in math2_original_rows else 0,
                    })

                sections_map = {}
                for skill in all_skills_with_progress:
                    section_name = skill['section']
                    if section_name not in sections_map:
                        sections_map[section_name] = {'section': section_name, 'skills': []}
                    sections_map[section_name]['skills'].append(skill)
                
                
                grouped_sections = list(sections_map.values())

                for section_group in grouped_sections:
                    section_group['skills'].sort(key=textbook_skill_sort_key)
                
                # [Fix] 對 sections 進行自然排序
                def natural_keys(text):
                    """
                    將字串拆解為數字與文字部分，以實現自然排序
                    例如: "1-10" -> ['', 1, '-', 10, '']
                    """
                    if not text:
                        return []
                    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', str(text))]
                
                grouped_sections.sort(key=lambda x: natural_keys(x['section']))


                return render_template('dashboard.html',
                                     view_mode='curriculum',
                                     level='skills',
                                     curriculum=curriculum,
                                     volume=volume,
                                     chapter=chapter,
                                     chapter_display=chapter_display,
                                     grouped_sections=grouped_sections,
                                     username=current_user.username,
                                     enrolled_classes=enrolled_classes,
                                     hide_curriculum_switch=hide_curriculum_switch)
            elif curriculum and volume:
                from core.utils import get_chapters_by_curriculum_volume

                chapters_raw = get_chapters_by_curriculum_volume(curriculum, volume)
                
                # [V2.0] 技高數學 B 系列章節卡片編號修正邏輯
                is_mathb = (curriculum == 'vocational' and 'B' in str(volume))
                
                if is_mathb:
                    # 取得各章節代表性的小節資訊，用於排序與重新編號
                    chapter_info = []
                    for ch in chapters_raw:
                        rep = SkillCurriculum.query.filter_by(
                            curriculum=curriculum, volume=volume, chapter=ch
                        ).order_by(SkillCurriculum.display_order).first()
                        chapter_info.append({
                            'raw': ch,
                            'section': rep.section if rep else "",
                            'display_order': rep.display_order if rep else 999
                        })
                    
                    # 依據 section (1-1, 1-2...) 進行自然排序
                    def section_sort_key(item):
                        sec = str(item['section'] or "")
                        match = re.search(r'(\d+)-(\d+)', sec)
                        if match:
                            return (int(match.group(1)), int(match.group(2)))
                        return (999, 999)
                    
                    chapter_info.sort(key=section_sort_key)
                    
                    from core.utils import format_vocational_b_section_display
                    chapter_cards = []
                    for info in chapter_info:
                        ch_raw = info['raw']
                        sec_str = str(info['section'] or "")
                        
                        new_display = format_vocational_b_section_display(ch_raw, sec_str)
                            
                        chapter_cards.append({
                            'raw': ch_raw,
                            'display': new_display
                        })
                else:
                    chapter_cards = [
                        {
                            'raw': ch,
                            'display': _clean_chapter_display(ch)
                        }
                        for ch in chapters_raw
                    ]

                return render_template('dashboard.html',
                                     view_mode='curriculum',
                                     level='chapters',
                                     curriculum=curriculum,
                                     volume=volume,
                                     chapter_cards=chapter_cards,
                                     username=current_user.username,
                                     enrolled_classes=enrolled_classes,
                                     hide_curriculum_switch=hide_curriculum_switch)
            elif curriculum:
                volumes = get_volumes_by_curriculum(curriculum)
                mock_exam_cards = []
                if curriculum == 'vocational':
                    from core.vocational_mock_exam_scope import mock_exam_cards as get_mock_exam_cards

                    mock_exam_cards = get_mock_exam_cards()

                # 新增：針對國中冊別的排序邏輯
                if curriculum == 'junior_high':
                    desired_order_jh = {
                        '數學1上': 0, '數學1下': 1, '數學2上': 2, '數學2下': 3, '數學3上': 4, '數學3下': 5
                    }
                    for grade in volumes:
                        volumes[grade].sort(key=lambda vol: desired_order_jh.get(vol, 99))

                if 11 in volumes:
                    desired_order_g11 = {
                        '數學3A': 0, '數學4A': 1,
                        '數學3B': 2, '數學4B': 3
                    }
                    volumes[11].sort(key=lambda vol: desired_order_g11.get(vol, 99))

                if 12 in volumes:
                    desired_order = {
                        '數學甲(上)': 0, '數學甲(下)': 1,
                        '數學乙(上)': 2, '數學乙(下)': 3,
                        '數學3A': 4, '數學3B': 5
                    }
                    volumes[12].sort(key=lambda vol: desired_order.get(vol, 99))

                if curriculum == 'junior_high':
                    grade_map = {
                        7: '七年級', 8: '八年級', 9: '九年級'
                    }
                else:
                    grade_map = {
                        10: '一年級', 11: '二年級', 12: '三年級'
                    }

                return render_template('dashboard.html',
                                     view_mode='curriculum',
                                     level='volumes',
                                     curriculum=curriculum,
                                     volumes=volumes,
                                     grade_map=grade_map,
                                     mock_exam_cards=mock_exam_cards,
                                     username=current_user.username,
                                     enrolled_classes=enrolled_classes,
                                     hide_curriculum_switch=hide_curriculum_switch)
        else:
            selected_category = request.args.get('category')

            if selected_category:
                skills = db.session.query(SkillInfo).filter_by(is_active=True, category=selected_category).order_by(SkillInfo.order_index).all()

                skills = [skill for skill in skills if _show_skill_on_dashboard(skill.skill_id)]
                card_metrics = _skill_card_metrics([skill.skill_id for skill in skills])
                
                dashboard_data = []
                for skill in skills:
                    prog = progress_dict.get(skill.skill_id, (skill.skill_id, 0, 0, 1))
                    mastery = card_metrics[skill.skill_id]
                    dashboard_data.append({
                        'skill': skill,
                        'skill_id': skill.skill_id,
                        'skill_ch_name': skill.skill_ch_name,
                        'skill_name': skill.skill_ch_name,
                        'description': skill.description,
                        **mastery,
                        'consecutive_correct': mastery['current_streak'],
                        'questions_solved': prog[2],
                        'current_level': prog[3]
                    })
                
                return render_template('dashboard.html', 
                                     dashboard_data=dashboard_data,
                                     view_mode='all',
                                     level='skills_in_category',
                                     category=selected_category,
                                     username=current_user.username,
                                     enrolled_classes=enrolled_classes,
                                     hide_curriculum_switch=hide_curriculum_switch)
            else:
                ordered_categories_query = db.session.query(SkillInfo.category)\
                    .join(SkillCurriculum, SkillInfo.skill_id == SkillCurriculum.skill_id)\
                    .filter(SkillCurriculum.curriculum == 'general', SkillInfo.is_active == True)\
                    .order_by(SkillCurriculum.grade, SkillCurriculum.display_order)\
                    .all()
                
                desired_order_list = []
                seen_categories = set()
                for row in ordered_categories_query:
                    category = row[0]
                    if category and category not in seen_categories:
                        desired_order_list.append(category)
                        seen_categories.add(category)
                
                all_category_rows = db.session.query(SkillInfo.category).filter(SkillInfo.is_active == True).distinct().all()
                categories = [row[0] for row in all_category_rows if row[0]]
                
                order_map = {category: index for index, category in enumerate(desired_order_list)}
                categories.sort(key=lambda cat: order_map.get(cat, 999))
                
                return render_template('dashboard.html',
                                     view_mode='all',
                                     level='categories',
                                     categories=categories,
                                     username=current_user.username,
                                     enrolled_classes=enrolled_classes,
                                     hide_curriculum_switch=hide_curriculum_switch)

    @app.route('/api/dashboard/skill-card-mastery')
    @login_required
    def dashboard_skill_card_mastery():
        """Refresh visible dashboard cards through the shared mastery aggregator."""
        skill_ids = list(dict.fromkeys(
            value.strip()
            for value in request.args.getlist('skill_id')
            if value and value.strip()
        ))[:200]
        from core.skill_card_mastery import build_skill_card_mastery

        return jsonify({
            'ok': True,
            'mastery': build_skill_card_mastery(
                student_id=current_user.id,
                skill_ids=skill_ids,
            ),
        })

    with app.app_context():
        install_sqlite_connection_hardening(db.engine, logger=app.logger)
        init_db(db.engine)
        
        # 確保 PromptTemplate 已經載入，使得 SQLAlchemy 能識別並在 create_all() 中建立這個資料表
        from core.models.prompt_template import PromptTemplate
        db.create_all()

        # 啟動安全提醒：若無 Gemini API Key，明確提示管理者前往後台設定。
        try:
            startup_api_key, _startup_source = resolve_gemini_api_key()
            if not startup_api_key:
                print("WARNING: No Gemini API Key found. Please set it in /admin/ai_prompt_settings")
        except Exception:
            print("WARNING: No Gemini API Key found. Please set it in /admin/ai_prompt_settings")

        try:
            created_count = bootstrap_prompt_templates()
            app.logger.info(f"Prompt template bootstrap done. created={created_count}")
        except Exception as e:
            app.logger.error(f"Prompt template bootstrap failed: {e}")
        if os.environ.get('SEED_DB_ONLY') != '1':
            configure_gemini(
                api_key=app.config['GEMINI_API_KEY'],
                model_name=app.config['GEMINI_MODEL_NAME']
            )
        if production:
            app.logger.info(
                "MathProject production application initialized debug=%s database=sqlite",
                app.debug,
            )

    return app

app = create_app()

if __name__ == '__main__':
    # 加入 use_reloader=False 以防止寫入檔案時伺服器自動重啟
    host = os.environ.get('HOST', '127.0.0.1')
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host=host, port=port, use_reloader=False)
