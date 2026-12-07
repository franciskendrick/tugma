"""Administrator and Discrete Structures pipeline inspection routes."""

import io
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Response, flash, redirect, render_template, request, session, url_for

import routes.helpers as helpers
from routes.helpers import login_required
from services.account_service import set_tutor_verified
from services.auth_service import AuthError, PermissionDenied, list_accounts, set_account_active
from services.pipeline import Services, fmt_range
from src.visualization import TUGMAVisualizer


def register_admin_routes(app):
    @app.route("/admin")
    @login_required("admin")
    def admin_root():
        return redirect(url_for("admin_home"))

    @app.route("/admin/home")
    @login_required("admin")
    def admin_home():
        data = helpers.get_pipeline_data()
        n_students = len(data["student_ids"])
        n_tutors = len(data["tutor_ids"])
        n_matched = len(data["matches"])
        n_waiting = len(data["unmatched"])
        unverified = data["tutors"][~data["tutors"]["verified"]].to_dict("records")
        sname = dict(zip(data["students"]["student_id"], data["students"]["name"]))
        unmatched_list = [
            {
                "name": sname.get(u["student_id"], f"Student #{u['student_id']}"),
                "reason": (
                    "Compatible tutors are already at full capacity."
                    if u["has_compatible"]
                    else "No tutor teaches the subject, matches language, and shares free time."
                ),
            }
            for u in data["unmatched"]
        ]
        return render_template(
            "admin/home.html",
            n_students=n_students,
            n_tutors=n_tutors,
            n_matched=n_matched,
            n_waiting=n_waiting,
            unverified=unverified,
            unmatched_list=unmatched_list,
        )

    @app.route("/admin/matches")
    @login_required("admin")
    def admin_matches():
        data = helpers.get_pipeline_data()
        tname = dict(zip(data["tutors"]["tutor_id"], data["tutors"]["name"]))
        sname = dict(zip(data["students"]["student_id"], data["students"]["name"]))
        match_rows = [
            {
                "student": sname.get(m["student_id"]),
                "tutor": tname.get(m["tutor_id"]),
                "subjects": ", ".join(data["subject_names"].get(c, c) for c in m["shared"]),
                "times": ", ".join(fmt_range(sl) for sl in m["slots"]) or "—",
            }
            for m in data["matches"]
        ]
        assigned = Counter(t for t, _ in data["pairs"])
        tutor_load = [
            {
                "name": r["name"],
                "assigned": assigned[r["tutor_id"]],
                "remaining": data["remaining"][r["tutor_id"]],
                "capacity": data["capacities"][r["tutor_id"]],
            }
            for _, r in data["tutors"].iterrows()
        ]
        unmatched_rows = [
            {
                "name": sname.get(u["student_id"]),
                "reason": (
                    "Compatible tutors are at full capacity."
                    if u["has_compatible"]
                    else "No compatible tutor (subject, schedule, or language mismatch)."
                ),
            }
            for u in data["unmatched"]
        ]
        return render_template(
            "admin/matches.html",
            match_rows=match_rows,
            tutor_load=tutor_load,
            unmatched_rows=unmatched_rows,
        )

    @app.route("/admin/people")
    @login_required("admin")
    def admin_people():
        data = helpers.get_pipeline_data()
        kind = request.args.get("kind", "students")
        if kind not in ("students", "tutors"):
            kind = "students"
        rows = data[kind].to_dict("records")
        return render_template("admin/people.html", kind=kind, rows=rows)

    @app.route("/admin/inspector")
    @login_required("admin")
    def admin_inspector():
        data = helpers.get_pipeline_data()
        tutors = data["tutors"].to_dict("records")
        students = data["students"].to_dict("records")
        tid = request.args.get("tutor_id", type=int) or (tutors[0]["tutor_id"] if tutors else None)
        sid = request.args.get("student_id", type=int) or (students[0]["student_id"] if students else None)

        report = None
        if tid and sid:
            svc = Services()
            try:
                report = svc.logic.evaluate(tid, sid)
            finally:
                svc.close()

        return render_template(
            "admin/inspector.html",
            tutors=tutors,
            students=students,
            selected_tid=tid,
            selected_sid=sid,
            report=report,
        )

    @app.route("/admin/accounts", methods=["GET", "POST"])
    @login_required("admin")
    def admin_accounts():
        user = helpers.current_user()
        db = helpers.get_db()
        if request.method == "POST":
            action = request.form.get("action")
            try:
                if action == "toggle_active":
                    target_id = request.form.get("target_user_id", type=int)
                    active = request.form.get("active") == "1"
                    set_account_active(db, user["user_id"], target_id, active)
                    flash("Account status updated.", "success")
                elif action == "toggle_verify":
                    tutor_id = request.form.get("tutor_id", type=int)
                    verified = request.form.get("verified") == "1"
                    set_tutor_verified(db, user["user_id"], tutor_id, verified)
                    flash("Tutor verification updated.", "success")
            except (AuthError, PermissionDenied) as err:
                flash(str(err), "error")
            return redirect(url_for("admin_accounts"))

        accounts = list_accounts(db, user["user_id"])
        tutors = db.fetch_all("SELECT tutor_id, name, course, grade_level, verified FROM tutors ORDER BY tutor_id")
        return render_template("admin/accounts.html", accounts=accounts, tutors=tutors)

    @app.route("/admin/settings", methods=["GET", "POST"])
    @login_required("admin")
    def admin_settings():
        if request.method == "POST":
            action = request.form.get("action")
            if action == "capacity":
                session["cap_mode"] = request.form.get("cap_mode", "stored")
                try:
                    session["cap_uniform"] = max(1, int(request.form.get("cap_uniform", 1)))
                except ValueError:
                    session["cap_uniform"] = 1
                flash("Matching capacity settings saved.", "success")
            return redirect(url_for("admin_settings"))

        return render_template(
            "admin/settings.html",
            cap_mode=session.get("cap_mode", "stored"),
            cap_uniform=session.get("cap_uniform", 1),
        )

    @app.route("/admin/toggle-multi-subject", methods=["POST"])
    @login_required("admin")
    def admin_toggle_multi_subject():
        enabled = request.form.get("multi_subject") == "1"
        helpers.set_multi_subject_mode(enabled)
        return redirect(request.referrer or url_for("admin_matching_works"))

    @app.route("/admin/matching-works")
    @login_required("admin")
    def admin_matching_works():
        data = helpers.get_pipeline_data()
        multi_subject = data.get("multi_subject", False)
        t_count = len(data["tutor_ids"])
        right_count = len(data["right_ids"])
        rel_count = len(data["graph_relation"])
        match_count = len(data["pairs"])
        ver = data["verification"]

        rel_set = set(data["graph_relation"])
        r_deg = Counter(r for _, r in data["pairs"])
        t_deg = Counter(t for t, _ in data["pairs"])
        total_cap = sum(data["capacities"].values())
        max_possible = min(right_count, total_cap)

        deg_label = (
            "No student has more than one tutor per subject (deg(s, subj) ≤ 1)"
            if multi_subject
            else "No student has more than one tutor (deg(s) ≤ 1)"
        )
        cap_bound_label = (
            "Matches never exceed what is possible (|M| ≤ min(|S'|, Σc))"
            if multi_subject
            else "Matches never exceed what is possible (|M| ≤ min(|S|, Σc))"
        )

        checks = [
            ("Every match is a compatible pair (M ⊆ R)", all((t, r) in rel_set for t, r in data["pairs"])),
            (deg_label, all(d <= 1 for d in r_deg.values())),
            ("No tutor is over their limit (deg(t) ≤ c)", all(t_deg[t] <= data["capacities"][t] for t in data["tutor_ids"])),
            (cap_bound_label, match_count <= max_possible),
            ("The graph has two separate sides (Bipartite)", ver.get("partitions_valid", False)),
            ("The graph's lines equal the compatible pairs (|E| = |R|)", ver.get("edges_valid", False)),
        ]

        return render_template(
            "admin/matching_works.html",
            total_pairs=t_count * right_count,
            rel_count=rel_count,
            match_count=match_count,
            checks=checks,
            multi_subject=multi_subject,
        )

    @app.route("/admin/graph.png")
    @login_required("admin")
    def admin_graph_png():
        data = helpers.get_pipeline_data()
        kind = request.args.get("kind", "compatibility")
        vis = TUGMAVisualizer()
        if kind == "selected":
            fig = vis.draw_after_matching(data["graph"], data["pairs"])
        else:
            fig = vis.draw_before_matching(data["graph"])

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="#FFFFFF")
        plt.close(fig)
        buf.seek(0)
        return Response(buf.getvalue(), mimetype="image/png")
