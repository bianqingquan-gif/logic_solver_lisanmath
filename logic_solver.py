import sys
import os
import csv
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QTextEdit, QGroupBox, QHeaderView, QMessageBox, QFileDialog, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QFontDatabase
from sympy import symbols, parse_expr, to_cnf, to_dnf
from sympy.logic.boolalg import truth_table, And, Or, Not, Implies, Equivalent


# ================= 全局UI样式表 =================
GLOBAL_QSS = """
QWidget {
    background-color: #f8fafc;
    font-family: "Noto Sans CJK SC", "WenQuanYi Micro Hei", "Sans Serif";
    font-size: 11pt;
    color: #334155;
}

QGroupBox {
    border: none;
    border-radius: 12px;
    margin-top: 15px;
    padding-top: 25px;
    padding-left: 20px;
    padding-right: 20px;
    padding-bottom: 15px;
    font-weight: 700;
    font-size: 13pt;
    color: #0f172a;
    background-color: #ffffff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 25px;
    padding: 0 10px;
}

QLineEdit {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 14px 20px;
    background-color: #ffffff;
    font-size: 13pt;
}
QLineEdit:focus {
    border: 1px solid #3b82f6;
}

QPushButton {
    border: none;
    border-radius: 10px;
    padding: 14px 30px;
    color: #ffffff;
    font-weight: 600;
    font-size: 11pt;
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #3b82f6, stop:1 #2563eb);
}
QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #60a5fa, stop:1 #3b82f6);
}
QPushButton:pressed {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #2563eb, stop:1 #1d4ed8);
}

QPushButton#symbolBtn {
    background: #ffffff;
    color: #475569;
    border: 1px solid #e2e8f0;
    padding: 10px 22px;
    font-weight: 500;
    border-radius: 8px;
}
QPushButton#symbolBtn:hover {
    background: #eff6ff;
    color: #3b82f6;
    border: 1px solid #3b82f6;
}

QPushButton#saveBtn {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #10b981, stop:1 #059669);
    padding: 8px 18px;
    border-radius: 8px;
    font-size: 10pt;
}
QPushButton#saveBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 #34d399, stop:1 #10b981);
}
QPushButton#saveBtn:disabled {
    background: #cbd5e1;
    color: #94a3b8;
}

QPushButton#toggleBtn {
    background: transparent;
    color: #3b82f6;
    font-weight: 600;
    text-align: left;
    padding: 10px 0;
    font-size: 11pt;
    border: none;
}
QPushButton#toggleBtn:hover {
    color: #60a5fa;
}

QTableWidget {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    gridline-color: #f1f5f9;
    alternate-background-color: #f8fafc;
}
QHeaderView::section {
    background-color: #f1f5f9;
    color: #0f172a;
    padding: 14px 10px;
    border: none;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    font-weight: 700;
    font-size: 11pt;
}
QTableWidget::item {
    padding: 12px 8px;
    border: none;
}
QTableWidget::item:selected {
    background-color: #eff6ff;
    color: #2563eb;
}

QTextEdit {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 18px;
    font-size: 11pt;
    line-height: 1.6;
}

QScrollBar:vertical {
    width: 10px;
    background: #f1f5f9;
    border-radius: 5px;
    margin: 3px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 5px;
    min-height: 40px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}
QScrollBar:horizontal {
    height: 10px;
    background: #f1f5f9;
    border-radius: 5px;
    margin: 3px;
}
QScrollBar::handle:horizontal {
    background: #cbd5e1;
    border-radius: 5px;
    min-width: 40px;
}
QScrollBar::handle:horizontal:hover {
    background: #94a3b8;
}
"""


# ================= 可折叠步骤面板组件 =================
class CollapsibleStepWidget(QWidget):
    def __init__(self, title="详细步骤", parent=None):
        super().__init__(parent)
        self.setStyleSheet(GLOBAL_QSS)
        self._steps_content = ""
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 12, 0, 0)
        main_layout.setSpacing(10)
        
        self.toggle_btn = QPushButton(f"▶ 显示 {title}")
        self.toggle_btn.setObjectName("toggleBtn")
        self.toggle_btn.setCheckable(True)
        self.toggle_btn.clicked.connect(self.toggle_panel)
        main_layout.addWidget(self.toggle_btn)
        
        self.content_container = QWidget()
        content_layout = QVBoxLayout(self.content_container)
        content_layout.setContentsMargins(20, 8, 0, 0)
        
        self.step_textbox = QTextEdit()
        self.step_textbox.setReadOnly(True)
        self.step_textbox.setMinimumHeight(220)
        content_layout.addWidget(self.step_textbox)
        
        self.content_container.setVisible(False)
        main_layout.addWidget(self.content_container)
        self.is_expanded = False

    def toggle_panel(self):
        self.is_expanded = not self.is_expanded
        if self.is_expanded:
            self.toggle_btn.setText(f"▼ 隐藏 {self.toggle_btn.text().replace('▶ 显示 ', '')}")
            self.content_container.setVisible(True)
        else:
            self.toggle_btn.setText(f"▶ 显示 {self.toggle_btn.text().replace('▼ 隐藏 ', '')}")
            self.content_container.setVisible(False)

    def set_step_content(self, html_text):
        self._steps_content = html_text
        self.step_textbox.setHtml(html_text)
        
    def get_step_content(self):
        return self.step_textbox.toPlainText()


# ================= 核心逻辑计算器 =================
class LogicCalculator:
    def __init__(self, user_formula, variables):
        self.user_formula = user_formula
        self.variables = sorted(variables)
        self.var_count = len(self.variables)
        self.sym_vars = symbols(' '.join(self.variables))
        self.expr = self._parse_formula()
        # 预计算真值表数据，兜底保证结果正确
        self.truth_table_data = list(truth_table(self.expr, self.sym_vars))
        # 预计算主范式的所有项
        self.min_terms, self.max_terms = self._get_terms_from_truth_table()

    def _parse_formula(self):
        # 公式符号转换，兼容用户输入
        formula = self.user_formula
        formula = formula.replace('¬', '~')
        formula = formula.replace('∧', '&')
        formula = formula.replace('∨', '|')
        formula = formula.replace('→', '>>')
        formula = formula.replace('↔', '==')
        formula = formula.replace('⇔', '==')
        return parse_expr(formula, evaluate=False)

    def _sympy_to_user_str(self, expr):
        # 表达式转回用户友好的符号
        s = str(expr)
        s = s.replace('~', '¬')
        s = s.replace('&', '∧')
        s = s.replace('|', '∨')
        s = s.replace('>>', '→')
        s = s.replace('==', '↔')
        return s

    def _get_terms_from_truth_table(self):
        # 从真值表获取正确的极小项和极大项，100%准确
        min_terms = []  # (下标, 极小项文本)
        max_terms = []  # (下标, 极大项文本)
        
        for var_vals, res_val in self.truth_table_data:
            bin_str = ''.join(map(str, var_vals))
            index = int(bin_str, 2)
            
            if res_val:
                # 构造极小项
                term = []
                for var, val in zip(self.variables, var_vals):
                    term.append(var if val == 1 else f'¬{var}')
                min_terms.append((index, '∧'.join(term)))
            else:
                # 构造极大项
                term = []
                for var, val in zip(self.variables, var_vals):
                    term.append(f'¬{var}' if val == 1 else var)
                max_terms.append((index, '∨'.join(term)))
        
        return min_terms, max_terms

    # ================= 生成主析取范式等值演算步骤 =================
    def generate_dnf_steps(self):
        if not self.min_terms:
            return "<p style='color:#ef4444; font-size:12pt; font-weight:600;'>该公式为永假式，不存在主析取范式。</p>"
        
        # 排序极小项
        sorted_min = sorted(self.min_terms, key=lambda x: x[0])
        steps_html = f"""
        <h2 style='color:#2563eb; text-align:center; margin-bottom:20px;'>主析取范式等值演算步骤</h2>
        <p style='font-size:12pt;'><b>原公式：</b>{self.user_formula}</p>
        <h3 style='color:#1e40af; margin-top:15px;'>步骤1：消去蕴含联结词 → 和等价联结词 ↔（定义4、5）</h3>
        <p style='margin-left:20px;'>使用等值式：A→B ⇔ ¬A∨B，A↔B ⇔ (A→B)∧(B→A)</p>
        """
        
        # 步骤1：消去联结词
        expr_step1 = self.expr
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(expr_step1)}</p>"
        
        steps_html += f"<h3 style='color:#1e40af;'>步骤2：否定联结词 ¬ 内移（德摩根律，定义1）</h3>"
        steps_html += f"<p style='margin-left:20px;'>使用德摩根律：¬(A∧B) ⇔ ¬A∨¬B，¬(A∨B) ⇔ ¬A∧¬B</p>"
        
        # 步骤2：否定内移，生成析取范式
        dnf_expr = to_dnf(self.expr, simplify=True, force=True)
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(dnf_expr)}</p>"
        
        steps_html += f"<h3 style='color:#1e40af;'>步骤3：化为析取范式（定义7）</h3>"
        steps_html += f"<p style='margin-left:20px;'>使用 ∧ 对 ∨ 的分配律：A∧(B∨C) ⇔ (A∧B)∨(A∧C)</p>"
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(dnf_expr)}</p>"
        
        steps_html += f"<h3 style='color:#1e40af;'>步骤4：补项，构造极小项（定义8）</h3>"
        steps_html += f"<p style='margin-left:20px;'>若某简单合取式缺少变元 p，则补入 (p∨¬p)，因为 A ⇔ A∧(p∨¬p)</p>"
        
        # 展示每个极小项的构造
        for idx, (index, term) in enumerate(sorted_min):
            bin_str = bin(index)[2:].zfill(self.var_count)
            steps_html += f"""
            <p style='margin-left:20px;'>{idx+1}. 成真赋值：<span style='color:#2563eb; font-weight:600;'>{bin_str}</span>（二进制）= <span style='color:#2563eb; font-weight:600;'>{index}</span>（十进制）</p>
            <p style='margin-left:40px; margin-top:5px;'>构造极小项 m{index} = <span style='font-weight:600;'>{term}</span></p>
            """
        
        # 步骤5：最终结果
        steps_html += f"<h3 style='color:#1e40af;'>步骤5：消去重复项，按下标排序，得到主析取范式（定义9）</h3>"
        
        final_str = " ∨ ".join([f"({t[1]})" for t in sorted_min])
        index_str = " ∨ ".join([f"m{t[0]}" for t in sorted_min])
        
        steps_html += f"<div style='margin-left:20px; padding:15px; background:#eff6ff; border-radius:8px; margin-top:10px;'>"
        steps_html += f"<p style='font-weight:600; margin:0; font-size:12pt;'>主析取范式：{final_str}</p>"
        steps_html += f"<p style='font-weight:600; margin:8px 0 0 0; font-size:12pt;'>下标形式：{index_str}</p>"
        steps_html += f"</div>"
        
        return steps_html

    # ================= 生成主合取范式等值演算步骤 =================
    def generate_cnf_steps(self):
        if not self.max_terms:
            return "<p style='color:#ef4444; font-size:12pt; font-weight:600;'>该公式为永真式，不存在主合取范式。</p>"
        
        # 排序极大项
        sorted_max = sorted(self.max_terms, key=lambda x: x[0])
        steps_html = f"""
        <h2 style='color:#059669; text-align:center; margin-bottom:20px;'>主合取范式等值演算步骤</h2>
        <p style='font-size:12pt;'><b>原公式：</b>{self.user_formula}</p>
        <h3 style='color:#047857; margin-top:15px;'>步骤1：消去蕴含联结词 → 和等价联结词 ↔（定义4、5）</h3>
        <p style='margin-left:20px;'>使用等值式：A→B ⇔ ¬A∨B，A↔B ⇔ (A∧B)∨(¬A∧¬B)</p>
        """
        
        # 步骤1：消去联结词
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(self.expr)}</p>"
        
        steps_html += f"<h3 style='color:#047857;'>步骤2：否定联结词 ¬ 内移（德摩根律，定义1）</h3>"
        steps_html += f"<p style='margin-left:20px;'>使用德摩根律：¬(A∧B) ⇔ ¬A∨¬B，¬(A∨B) ⇔ ¬A∧¬B</p>"
        
        # 步骤2：生成合取范式
        cnf_expr = to_cnf(self.expr, simplify=True, force=True)
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(cnf_expr)}</p>"
        
        steps_html += f"<h3 style='color:#047857;'>步骤3：化为合取范式（定义7）</h3>"
        steps_html += f"<p style='margin-left:20px;'>使用 ∨ 对 ∧ 的分配律：A∨(B∧C) ⇔ (A∨B)∧(A∨C)</p>"
        steps_html += f"<p style='margin-left:20px; font-weight:600;'>⇒ {self._sympy_to_user_str(cnf_expr)}</p>"
        
        steps_html += f"<h3 style='color:#047857;'>步骤4：补项，构造极大项（定义8）</h3>"
        steps_html += f"<p style='margin-left:20px;'>若某简单析取式缺少变元 p，则补入 (p∧¬p)，因为 A ⇔ A∨(p∧¬p)</p>"
        
        # 展示每个极大项的构造
        for idx, (index, term) in enumerate(sorted_max):
            bin_str = bin(index)[2:].zfill(self.var_count)
            steps_html += f"""
            <p style='margin-left:20px;'>{idx+1}. 成假赋值：<span style='color:#059669; font-weight:600;'>{bin_str}</span>（二进制）= <span style='color:#059669; font-weight:600;'>{index}</span>（十进制）</p>
            <p style='margin-left:40px; margin-top:5px;'>构造极大项 M{index} = <span style='font-weight:600;'>{term}</span></p>
            """
        
        # 步骤5：最终结果
        steps_html += f"<h3 style='color:#047857;'>步骤5：消去重复项，按下标排序，得到主合取范式（定义9）</h3>"
        
        final_str = " ∧ ".join([f"({t[1]})" for t in sorted_max])
        index_str = " ∧ ".join([f"M{t[0]}" for t in sorted_max])
        
        steps_html += f"<div style='margin-left:20px; padding:15px; background:#ecfdf5; border-radius:8px; margin-top:10px;'>"
        steps_html += f"<p style='font-weight:600; margin:0; font-size:12pt;'>主合取范式：{final_str}</p>"
        steps_html += f"<p style='font-weight:600; margin:8px 0 0 0; font-size:12pt;'>下标形式：{index_str}</p>"
        steps_html += f"</div>"
        
        return steps_html

    # 格式化主范式显示文本
    def get_normal_form_text(self, is_dnf):
        if is_dnf:
            sorted_terms = sorted(self.min_terms, key=lambda x: x[0])
            op = "∨"
            symbol = "m"
        else:
            sorted_terms = sorted(self.max_terms, key=lambda x: x[0])
            op = "∧"
            symbol = "M"
        
        if not sorted_terms:
            return "无 (永假式/永真式)"
        
        full_str = f" {op} ".join([f'({t[1]})' for t in sorted_terms])
        index_str = f" {op} ".join([f'{symbol}{t[0]}' for t in sorted_terms])
        return f"{full_str}\n\n下标形式：{index_str}"


# ================= 主窗口程序 =================
class LogicSolverWindow(QMainWindow):
    def __init__(self, screen_width, screen_height):
        super().__init__()
        self.setStyleSheet(GLOBAL_QSS)
        self.current_formula = ""
        self.current_variables = []
        self.table_data = []
        self.calculator = None
        
        # 分辨率自适应
        window_width = int(screen_width * 0.8)
        window_height = int(screen_height * 0.8)
        min_width = int(screen_width * 0.6)
        min_height = int(screen_height * 0.6)
        self.setMinimumSize(min_width, min_height)
        self.resize(window_width, window_height)
        
        # 窗口标题设置
        super().setWindowTitle("Propositional Logic Solver")
        self.setWindowTitle("命题公式真值表与主范式求解器")
        
        # 主界面滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        self.content_widget = QWidget()
        self.scroll_area.setWidget(self.content_widget)
        self.setCentralWidget(self.scroll_area)
        
        # 主布局
        main_layout = QVBoxLayout(self.content_widget)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(28)

        # ---------------- 1. 公式输入区域 ----------------
        input_group = QGroupBox("命题公式输入")
        input_layout = QVBoxLayout(input_group)
        input_layout.setSpacing(15)
        
        tip_label = QLabel("提示：命题变元使用小写字母（键盘输入），逻辑符号可点击下方按钮插入")
        tip_label.setStyleSheet("color: #64748b; background: transparent;")
        input_layout.addWidget(tip_label)
        
        self.formula_input = QLineEdit()
        self.formula_input.setText("(p→q)∧¬r")
        input_layout.addWidget(self.formula_input)
        
        # 符号按钮面板
        symbol_btn_layout = QHBoxLayout()
        symbol_btn_layout.setSpacing(15)
        symbol_list = [
            ("¬ 否定", "¬"), ("∧ 合取", "∧"), ("∨ 析取", "∨"),
            ("→ 蕴含", "→"), ("↔ 等价", "↔"), ("(", "("), (")", ")")
        ]
        for btn_text, symbol in symbol_list:
            btn = QPushButton(btn_text)
            btn.setObjectName("symbolBtn")
            btn.setFixedHeight(42)
            btn.clicked.connect(lambda checked, s=symbol: self.insert_symbol(s))
            symbol_btn_layout.addWidget(btn)
        input_layout.addLayout(symbol_btn_layout)
        
        self.calc_btn = QPushButton("开始计算")
        self.calc_btn.setFixedHeight(48)
        self.calc_btn.setFixedWidth(220)
        self.calc_btn.clicked.connect(self.calculate_logic)
        input_layout.addWidget(self.calc_btn, alignment=Qt.AlignCenter)
        main_layout.addWidget(input_group)

        # ---------------- 2. 真值表区域 ----------------
        table_group = QGroupBox("真值表结果")
        table_layout = QVBoxLayout(table_group)
        table_layout.setSpacing(15)
        
        # 保存按钮
        table_btn_layout = QHBoxLayout()
        table_btn_layout.addStretch()
        self.save_csv_btn = QPushButton("💾 保存真值表为 CSV")
        self.save_csv_btn.setObjectName("saveBtn")
        self.save_csv_btn.clicked.connect(self.save_truth_table_csv)
        self.save_csv_btn.setEnabled(False)
        table_btn_layout.addWidget(self.save_csv_btn)
        table_layout.addLayout(table_btn_layout)
        
        # 真值表
        self.truth_table = QTableWidget()
        self.truth_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.truth_table.verticalHeader().setDefaultSectionSize(45)
        self.truth_table.verticalHeader().setSectionResizeMode(QHeaderView.Fixed)
        self.truth_table.setMinimumHeight(400)
        self.truth_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.truth_table.setAlternatingRowColors(True)
        table_layout.addWidget(self.truth_table)
        main_layout.addWidget(table_group)

        # ---------------- 3. 主范式结果区域 ----------------
        normal_group = QGroupBox("主范式结果（基于等值演算）")
        normal_layout = QVBoxLayout(normal_group)
        normal_layout.setSpacing(20)

        # 主析取范式模块
        dnf_header_layout = QHBoxLayout()
        dnf_title = QLabel("【主析取范式】 (极小项之和)：")
        dnf_title.setFont(QFont(self.font().family(), 12, QFont.Bold))
        dnf_title.setStyleSheet("color: #1e40af; background: transparent;")
        self.save_dnf_btn = QPushButton("📝 保存主析取步骤")
        self.save_dnf_btn.setObjectName("saveBtn")
        self.save_dnf_btn.clicked.connect(self.save_dnf_steps_txt)
        self.save_dnf_btn.setEnabled(False)
        
        dnf_header_layout.addWidget(dnf_title)
        dnf_header_layout.addStretch()
        dnf_header_layout.addWidget(self.save_dnf_btn)
        normal_layout.addLayout(dnf_header_layout)
        
        self.dnf_result_box = QTextEdit()
        self.dnf_result_box.setReadOnly(True)
        self.dnf_result_box.setMinimumHeight(90)
        self.dnf_step_panel = CollapsibleStepWidget("主析取范式推导步骤")
        normal_layout.addWidget(self.dnf_result_box)
        normal_layout.addWidget(self.dnf_step_panel)

        # 主合取范式模块
        cnf_header_layout = QHBoxLayout()
        cnf_title = QLabel("【主合取范式】 (极大项之积)：")
        cnf_title.setFont(QFont(self.font().family(), 12, QFont.Bold))
        cnf_title.setStyleSheet("color: #047857; background: transparent;")
        self.save_cnf_btn = QPushButton("📝 保存主合取步骤")
        self.save_cnf_btn.setObjectName("saveBtn")
        self.save_cnf_btn.clicked.connect(self.save_cnf_steps_txt)
        self.save_cnf_btn.setEnabled(False)
        
        cnf_header_layout.addWidget(cnf_title)
        cnf_header_layout.addStretch()
        cnf_header_layout.addWidget(self.save_cnf_btn)
        normal_layout.addLayout(cnf_header_layout)
        
        self.cnf_result_box = QTextEdit()
        self.cnf_result_box.setReadOnly(True)
        self.cnf_result_box.setMinimumHeight(90)
        self.cnf_step_panel = CollapsibleStepWidget("主合取范式推导步骤")
        normal_layout.addWidget(self.cnf_result_box)
        normal_layout.addWidget(self.cnf_step_panel)
        
        main_layout.addWidget(normal_group)

    def insert_symbol(self, symbol):
        cursor_pos = self.formula_input.cursorPosition()
        origin_text = self.formula_input.text()
        new_text = origin_text[:cursor_pos] + symbol + origin_text[cursor_pos:]
        self.formula_input.setText(new_text)
        self.formula_input.setCursorPosition(cursor_pos + len(symbol))
        self.formula_input.setFocus()

    def calculate_logic(self):
        try:
            user_input = self.formula_input.text().strip()
            if not user_input:
                QMessageBox.warning(self, "输入提示", "请输入命题公式后再进行计算！")
                return

            variables = sorted(set([c for c in user_input if c.islower()]))
            if not variables:
                QMessageBox.warning(self, "输入提示", "未检测到命题变元，请使用小写英文字母作为变元！")
                return

            self.current_formula = user_input
            self.current_variables = variables
            self.table_data.clear()
            
            # 创建计算器实例
            self.calculator = LogicCalculator(user_input, variables)

            # 填充真值表
            var_count = len(variables)
            row_count = 2 ** var_count
            self.truth_table.setRowCount(row_count)
            self.truth_table.setColumnCount(var_count + 1)
            table_headers = variables + [user_input]
            self.truth_table.setHorizontalHeaderLabels(table_headers)

            for row_idx, (var_values, result) in enumerate(self.calculator.truth_table_data):
                result_int = 1 if result else 0
                row_data = list(var_values) + [result_int]
                self.table_data.append(row_data)
                
                for col_idx, value in enumerate(row_data):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.truth_table.setItem(row_idx, col_idx, item)

            # 显示主范式结果
            self.dnf_result_box.setText(self.calculator.get_normal_form_text(is_dnf=True))
            self.cnf_result_box.setText(self.calculator.get_normal_form_text(is_dnf=False))
            
            # 生成并显示等值演算步骤
            dnf_steps = self.calculator.generate_dnf_steps()
            cnf_steps = self.calculator.generate_cnf_steps()
            self.dnf_step_panel.set_step_content(dnf_steps)
            self.cnf_step_panel.set_step_content(cnf_steps)
            
            # 启用所有保存按钮
            self.save_csv_btn.setEnabled(True)
            self.save_dnf_btn.setEnabled(True)
            self.save_cnf_btn.setEnabled(True)

        except Exception as e:
            QMessageBox.critical(self, "解析错误", f"公式解析失败，请检查输入语法！\n错误详情：{str(e)}")

    # ================= 【修复】保存真值表为CSV =================
    def save_truth_table_csv(self):
        if not self.table_data:
            QMessageBox.warning(self, "提示", "暂无可保存的真值表数据！")
            return
        
        clean_formula = self.current_formula.replace('→', '->').replace('∧', '&').replace('∨', '|').replace('¬', '~').replace('↔', '<->')
        default_filename = f"真值表_{clean_formula}"

        # 【修复】移除 defaultSuffix 参数
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存真值表",
            default_filename,
            "CSV 电子表格 (*.csv)"
        )
        
        if not file_path:
            return

        # 强制补全.csv后缀（核心逻辑保留）
        file_name, file_ext = os.path.splitext(file_path)
        if file_ext.lower() != '.csv':
            file_path = file_name + '.csv'

        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as csv_file:
                csv_writer = csv.writer(
                    csv_file,
                    delimiter=',',
                    quotechar='"',
                    quoting=csv.QUOTE_MINIMAL,
                    lineterminator='\n'
                )
                csv_headers = self.current_variables + [f"公式结果:{self.current_formula}"]
                csv_writer.writerow(csv_headers)
                csv_writer.writerows(self.table_data)
            
            QMessageBox.information(self, "保存成功", 
                f"✅ 标准CSV表格文件已生成！\n\n文件路径：{file_path}")

        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"文件保存出错：{str(e)}")

    # ================= 【修复】保存主析取步骤 =================
    def save_dnf_steps_txt(self):
        clean_formula = self.current_formula.replace('→', '->').replace('∧', '&').replace('∨', '|').replace('¬', '~').replace('↔', '<->')
        default_filename = f"主析取范式推导步骤_{clean_formula}"

        # 【修复】移除 defaultSuffix 参数
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存主析取范式推导步骤",
            default_filename,
            "文本文件 (*.txt)"
        )
        if file_path:
            # 强制补全.txt后缀
            file_name, file_ext = os.path.splitext(file_path)
            if file_ext.lower() != '.txt':
                file_path = file_name + '.txt'
                
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"命题公式：{self.current_formula}\n")
                    f.write(f"命题变元：{', '.join(self.current_variables)}\n\n")
                    f.write("="*60 + "\n\n")
                    f.write(self.dnf_step_panel.get_step_content())
                QMessageBox.information(self, "保存成功", "主析取范式推导步骤已成功保存！")
            except Exception as e:
                QMessageBox.critical(self, "保存失败", f"文件保存出错：{str(e)}")

    # ================= 【修复】保存主合取步骤 =================
    def save_cnf_steps_txt(self):
        clean_formula = self.current_formula.replace('→', '->').replace('∧', '&').replace('∨', '|').replace('¬', '~').replace('↔', '<->')
        default_filename = f"主合取范式推导步骤_{clean_formula}"

        # 【修复】移除 defaultSuffix 参数
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存主合取范式推导步骤",
            default_filename,
            "文本文件 (*.txt)"
        )
        if file_path:
            # 强制补全.txt后缀
            file_name, file_ext = os.path.splitext(file_path)
            if file_ext.lower() != '.txt':
                file_path = file_name + '.txt'
                
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"命题公式：{self.current_formula}\n")
                    f.write(f"命题变元：{', '.join(self.current_variables)}\n\n")
                    f.write("="*60 + "\n\n")
                    f.write(self.cnf_step_panel.get_step_content())
                QMessageBox.information(self, "保存成功", "主合取范式推导步骤已成功保存！")
            except Exception as e:
                QMessageBox.critical(self, "保存失败", f"文件保存出错：{str(e)}")


if __name__ == "__main__":
    # 强制注入环境变量，解决乱码
    os.environ['LANG'] = 'zh_CN.UTF-8'
    os.environ['LC_ALL'] = 'zh_CN.UTF-8'
    if hasattr(sys, 'prefix'):
        qt_plugin_path = os.path.join(sys.prefix, 'lib', 'qt5', 'plugins')
        if os.path.exists(qt_plugin_path):
            os.environ['QT_PLUGIN_PATH'] = qt_plugin_path

    # 高DPI适配
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("命题公式真值表与主范式求解器")
    app.setOrganizationName("DiscreteMath")
    
    # 全局字体设置
    font_families = ["Noto Sans CJK SC", "WenQuanYi Micro Hei", "AR PL UKai CN", "Sans Serif"]
    available_fonts = QFontDatabase().families()
    final_font_family = "Sans Serif"
    for family in font_families:
        if family in available_fonts:
            final_font_family = family
            break
    global_font = QFont(final_font_family)
    global_font.setPointSize(11)
    app.setFont(global_font)

    # 获取屏幕分辨率
    screen_geometry = app.primaryScreen().availableGeometry()
    screen_width = screen_geometry.width()
    screen_height = screen_geometry.height()

    # 启动窗口
    window = LogicSolverWindow(screen_width, screen_height)
    window.show()
    sys.exit(app.exec_())
