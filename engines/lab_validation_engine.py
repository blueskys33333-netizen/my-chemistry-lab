
"""
MY CHEMISTRY LAB
Lab Validation Engine

실험실 작업 공간, 물질, 도구 및 환경 데이터의
유효성을 검사하는 엔진.
"""

import math
import copy


class LabValidationEngine:

    def __init__(self):

        self.last_report = None

        self.required_object_fields = [
            "id",
            "name",
            "category",
            "position"
        ]

        self.valid_labs = [
            "micro",
            "macro"
        ]

        self.valid_categories = [
            "material",
            "tool",
            "particle",
            "molecule",
            "atom",
            "container",
            "other"
        ]

    # ---------------------------------
    # 기본 검사
    # ---------------------------------

    @staticmethod
    def is_number(value):

        if isinstance(value, bool):
            return False

        return (
            isinstance(value, (int, float))
            and math.isfinite(value)
        )

    @staticmethod
    def is_non_empty_string(value):

        return (
            isinstance(value, str)
            and bool(value.strip())
        )

    # ---------------------------------
    # 물체 검사
    # ---------------------------------

    def validate_object(self, obj):

        errors = []
        warnings = []

        if not isinstance(obj, dict):

            return {
                "valid": False,
                "errors": ["물체 데이터는 사전이어야 합니다."],
                "warnings": []
            }

        for field in self.required_object_fields:

            if field not in obj:
                errors.append(
                    f"필수 항목이 없습니다: {field}"
                )

        if "id" in obj:

            if not self.is_non_empty_string(obj["id"]):
                errors.append("물체 ID가 올바르지 않습니다.")

        if "name" in obj:

            if not self.is_non_empty_string(obj["name"]):
                errors.append("물체 이름이 비어 있습니다.")

        if "category" in obj:

            category = obj["category"]

            if category not in self.valid_categories:
                warnings.append(
                    f"등록되지 않은 카테고리입니다: {category}"
                )

        if "position" in obj:

            position = obj["position"]

            if not isinstance(position, dict):

                errors.append(
                    "position은 사전이어야 합니다."
                )

            else:

                for axis in ["x", "y"]:

                    if axis not in position:

                        errors.append(
                            f"좌표 {axis}가 없습니다."
                        )

                    elif not self.is_number(position[axis]):

                        errors.append(
                            f"좌표 {axis}가 숫자가 아닙니다."
                        )

        if "properties" in obj:

            if not isinstance(obj["properties"], dict):

                errors.append(
                    "properties는 사전이어야 합니다."
                )

        if "visible" in obj:

            if not isinstance(obj["visible"], bool):

                errors.append(
                    "visible은 참 또는 거짓이어야 합니다."
                )

        if "locked" in obj:

            if not isinstance(obj["locked"], bool):

                errors.append(
                    "locked는 참 또는 거짓이어야 합니다."
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    # ---------------------------------
    # 작업 공간 검사
    # ---------------------------------

    def validate_workspace(self, workspace):

        errors = []
        warnings = []

        if not isinstance(workspace, dict):

            return {
                "valid": False,
                "errors": ["작업 공간 데이터가 잘못되었습니다."],
                "warnings": [],
                "object_reports": {}
            }

        lab = workspace.get("lab")

        if lab is not None:

            if lab not in self.valid_labs:

                warnings.append(
                    f"알 수 없는 실험실 유형입니다: {lab}"
                )

        objects = workspace.get("objects", {})

        if not isinstance(objects, dict):

            errors.append(
                "objects는 사전 형태여야 합니다."
            )

            objects = {}

        object_reports = {}
        known_ids = set()

        for key, obj in objects.items():

            report = self.validate_object(obj)

            object_reports[str(key)] = report

            errors.extend(
                [
                    f"{key}: {error}"
                    for error in report["errors"]
                ]
            )

            warnings.extend(
                [
                    f"{key}: {warning}"
                    for warning in report["warnings"]
                ]
            )

            if isinstance(obj, dict):

                object_id = obj.get("id")

                if object_id in known_ids:

                    errors.append(
                        f"중복된 물체 ID가 있습니다: {object_id}"
                    )

                known_ids.add(object_id)

                if object_id != key:

                    warnings.append(
                        f"물체 ID와 저장 키가 다릅니다: {key}"
                    )

        viewport = workspace.get("viewport", {})

        if not isinstance(viewport, dict):

            errors.append(
                "viewport는 사전이어야 합니다."
            )

        else:

            for key in ["x", "y"]:

                if key in viewport:

                    if not self.is_number(viewport[key]):

                        errors.append(
                            f"뷰포트 {key} 값이 잘못되었습니다."
                        )

            if "zoom" in viewport:

                zoom = viewport["zoom"]

                if not self.is_number(zoom) or zoom <= 0:

                    errors.append(
                        "뷰포트 확대 비율은 양수여야 합니다."
                    )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "object_reports": object_reports,
            "object_count": len(objects)
        }

    # ---------------------------------
    # 환경 변수 검사
    # ---------------------------------

    def validate_environment(self, environment):

        errors = []
        warnings = []

        if not isinstance(environment, dict):

            return {
                "valid": False,
                "errors": ["환경 데이터가 잘못되었습니다."],
                "warnings": []
            }

        for name, value in environment.items():

            if not self.is_number(value):

                errors.append(
                    f"{name} 값은 유효한 숫자여야 합니다."
                )

        if "temperature" in environment:

            if environment["temperature"] < 0:

                errors.append(
                    "절대온도(K)는 음수일 수 없습니다."
                )

        if "pressure" in environment:

            if environment["pressure"] < 0:

                errors.append(
                    "압력은 음수일 수 없습니다."
                )

        if "volume" in environment:

            if environment["volume"] <= 0:

                errors.append(
                    "부피는 0보다 커야 합니다."
                )

        if "concentration" in environment:

            if environment["concentration"] < 0:

                errors.append(
                    "농도는 음수일 수 없습니다."
                )

        if "zoom" in environment:

            if environment["zoom"] <= 0:

                errors.append(
                    "확대 비율은 0보다 커야 합니다."
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    # ---------------------------------
    # 실험 입력 데이터 검사
    # ---------------------------------

    def validate_experiment(self, experiment):

        errors = []
        warnings = []

        if not isinstance(experiment, dict):

            return {
                "valid": False,
                "errors": ["실험 데이터가 잘못되었습니다."],
                "warnings": []
            }

        if "name" in experiment:

            if not self.is_non_empty_string(experiment["name"]):

                errors.append(
                    "실험 이름이 올바르지 않습니다."
                )

        if "materials" in experiment:

            if not isinstance(experiment["materials"], list):

                errors.append(
                    "materials는 리스트여야 합니다."
                )

        if "environment" in experiment:

            report = self.validate_environment(
                experiment["environment"]
            )

            errors.extend(report["errors"])
            warnings.extend(report["warnings"])

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    # ---------------------------------
    # 전체 검사
    # ---------------------------------

    def validate_all(
        self,
        workspace=None,
        environment=None,
        experiment=None
    ):

        reports = {}

        if workspace is not None:

            reports["workspace"] = (
                self.validate_workspace(workspace)
            )

        if environment is not None:

            reports["environment"] = (
                self.validate_environment(environment)
            )

        if experiment is not None:

            reports["experiment"] = (
                self.validate_experiment(experiment)
            )

        errors = []
        warnings = []

        for name, report in reports.items():

            errors.extend(
                [
                    f"{name}: {error}"
                    for error in report["errors"]
                ]
            )

            warnings.extend(
                [
                    f"{name}: {warning}"
                    for warning in report["warnings"]
                ]
            )

        result = {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "reports": reports
        }

        self.last_report = copy.deepcopy(result)

        return result

    # ---------------------------------
    # 최근 검사 결과
    # ---------------------------------

    def get_last_report(self):

        if self.last_report is None:
            return None

        return copy.deepcopy(self.last_report)


def create_lab_validation_engine():

    return LabValidationEngine()
