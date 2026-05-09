import os
import re
import ast
import subprocess
from typing import List, Dict, Any

# 代码扫描Agent
class CodeScanAgent:
    def __init__(self, project_path: str):
        self.project_path = project_path
        self.code_files = []

    def scan_python_files(self) -> List[str]:
        self.code_files.clear()
        for root, dirs, files in os.walk(self.project_path):
            for file in files:
                if file.endswith(".py") and not file.startswith("_"):
                    self.code_files.append(os.path.join(root, file))
        return self.code_files

    def parse_ast(self, file_path: str) -> Dict[str, Any]:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
            tree = ast.parse(code)
            functions = []
            classes = []
            issues = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        "name": node.name,
                        "lineno": node.lineno,
                        "args": [a.arg for a in node.args.args]
                    })
                if isinstance(node, ast.ClassDef):
                    classes.append({"name": node.name, "lineno": node.lineno})

            return {
                "file": file_path,
                "functions": functions,
                "classes": classes,
                "issues": issues,
                "code_length": len(code.split("\n")),
                "raw_code": code
            }
        except Exception as e:
            return {"error": str(e)}

# 智能诊断Agent
class DiagnoseAgent:
    def diagnose(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        if "error" in parsed_data:
            return {"level": "致命", "reason": parsed_data["error"], "issues": [], "suggestion": ""}
        code = parsed_data["raw_code"]
        issues = []

        for func in parsed_data["functions"]:
            issues.append(f"函数 {func['name']} 建议优化结构拆分")

        if "def " in code and '"""' not in code:
            issues.append("大量函数缺少文档注释，可维护性差")

        if re.findall(r'["\']\w{10,}["\']', code):
            issues.append("检测到硬编码字符串，建议抽为常量配置")

        level = "低"
        if len(issues) > 10:
            level = "高"
        elif len(issues) > 3:
            level = "中"

        return {
            "file": parsed_data["file"],
            "level": level,
            "issues": issues,
            "suggestion": "优化代码结构、补充注释、提取常量消除硬编码"
        }

# 修复生成Agent
class FixGenerateAgent:
    def generate_fix(self, diagnose_result: Dict[str, Any], original_code: str) -> str:
        fixed_code = original_code
        if "缺少文档注释" in str(diagnose_result["issues"]):
            lines = fixed_code.split("\n")
            new_lines = []
            for line in lines:
                new_lines.append(line)
                if line.strip().startswith("def "):
                    func_name = line.strip().split("def ")[1].split("(")[0]
                    new_lines.append(f'    """AI自动补充：{func_name} 函数业务逻辑"""')
            fixed_code = "\n".join(new_lines)
        return fixed_code

# 验证闭环Agent
class VerifyAgent:
    def verify_code(self, fixed_code: str) -> Dict[str, Any]:
        temp_file = "temp_check.py"
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                f.write(fixed_code)
            result = subprocess.run(
                ["python", "-m", "py_compile", temp_file],
                capture_output=True, text=True
            )
            os.remove(temp_file)
            if result.returncode == 0:
                return {"status": "通过", "msg": "修复代码语法校验合法"}
            else:
                return {"status": "失败", "msg": result.stderr}
        except Exception as e:
            return {"status": "异常", "msg": str(e)}

# 多Agent总调度
class CodeDigitalTwinAgent:
    def __init__(self, project_path: str):
        self.scan_agent = CodeScanAgent(project_path)
        self.diagnose_agent = DiagnoseAgent()
        self.fix_agent = FixGenerateAgent()
        self.verify_agent = VerifyAgent()
        self.project_path = project_path

    def run(self):
        print("===== AI 代码数字孪生智能诊断系统 =====")
        print(f"扫描项目路径：{self.project_path}\n")
        files = self.scan_agent.scan_python_files()
        print(f"共扫描到 {len(files)} 个Python代码文件\n")

        for file in files:
            print(f"————————————————————")
            print(f"分析文件：{file}")
            parsed = self.scan_agent.parse_ast(file)
            diagnose = self.diagnose_agent.diagnose(parsed)
            print(f"风险等级：{diagnose['level']}")
            print(f"问题列表：{diagnose['issues']}")
            print(f"优化建议：{diagnose['suggestion']}")

            fixed_code = self.fix_agent.generate_fix(diagnose, parsed.get("raw_code", ""))
            verify = self.verify_agent.verify_code(fixed_code)
            print(f"修复验证：{verify['status']} | {verify['msg']}\n")
        print("===== 全部文件诊断完成 =====")

if __name__ == "__main__":
    # 可修改为你要检测的项目路径，默认当前目录
    SCAN_PATH = "./"
    agent = CodeDigitalTwinAgent(SCAN_PATH)
    agent.run()