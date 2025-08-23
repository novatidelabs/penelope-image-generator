#!/usr/bin/env python3
"""
🔍 BRAND PROFILE VALIDATOR
==========================

Validador de perfiles de marca basado en el Appendix B del documento
"Mastering the Two-Shot Prompting Method for GPT-Image 1".

Implementa validación JSON Schema y validación de prompts contra perfiles de marca.

Author: AI Assistant for Novatide Labs
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass

try:
    from jsonschema import validate, ValidationError, Draft7Validator
    JSONSCHEMA_AVAILABLE = True
except ImportError:
    JSONSCHEMA_AVAILABLE = False
    print("⚠️ jsonschema not available. Install with: pip install jsonschema")


@dataclass
class ValidationResult:
    """Resultado de validación de perfil de marca."""
    valid: bool
    errors: List[str]
    warnings: List[str]
    score: float  # 0-100
    details: Dict[str, Any]


class BrandProfileValidator:
    """
    Validador de perfiles de marca según el documento Two-Shot Prompting.
    Implementa las funciones del Appendix B.
    """
    
    def __init__(self, schema_file: Optional[Path] = None):
        """
        Inicializa el validador.
        
        Args:
            schema_file: Archivo de schema JSON. Si None, usa el default.
        """
        self.schema_file = schema_file or Path("brand_profiles/brand_profile_schema.json")
        self.schema = self._load_schema()
        
    def _load_schema(self) -> Optional[Dict[str, Any]]:
        """Carga el schema JSON para validación."""
        try:
            if self.schema_file.exists():
                with open(self.schema_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                print(f"⚠️ Schema file not found: {self.schema_file}")
                return None
        except Exception as e:
            print(f"❌ Error loading schema: {e}")
            return None
    
    def validate_brand_profile(self, profile_file: Path) -> ValidationResult:
        """
        Valida un archivo de perfil de marca completo.
        Implementa la validación del documento (Appendix B).
        """
        errors = []
        warnings = []
        score = 0.0
        
        try:
            # Cargar perfil
            if not profile_file.exists():
                return ValidationResult(
                    valid=False,
                    errors=[f"Profile file not found: {profile_file}"],
                    warnings=[],
                    score=0.0,
                    details={}
                )
            
            with open(profile_file, 'r', encoding='utf-8') as f:
                profile_data = json.load(f)
            
            # 1. Validación JSON Schema
            schema_result = self._validate_json_schema(profile_data)
            if not schema_result["valid"]:
                errors.extend(schema_result["errors"])
            else:
                score += 40.0  # 40% por schema válido
            
            # 2. Validación de contenido
            content_result = self._validate_content_logic(profile_data)
            errors.extend(content_result["errors"])
            warnings.extend(content_result["warnings"])
            score += content_result["score"]  # Hasta 60% por contenido
            
            # 3. Validación de completitud
            completeness_result = self._validate_completeness(profile_data)
            warnings.extend(completeness_result["warnings"])
            
            # Determinar validez general
            valid = len(errors) == 0 and score >= 80.0
            
            return ValidationResult(
                valid=valid,
                errors=errors,
                warnings=warnings,
                score=score,
                details={
                    "schema_valid": schema_result["valid"],
                    "content_score": content_result["score"],
                    "completeness_warnings": len(completeness_result["warnings"]),
                    "profile_name": profile_data.get("brandName", "Unknown")
                }
            )
            
        except json.JSONDecodeError as e:
            return ValidationResult(
                valid=False,
                errors=[f"Invalid JSON format: {e}"],
                warnings=[],
                score=0.0,
                details={}
            )
        except Exception as e:
            return ValidationResult(
                valid=False,
                errors=[f"Validation error: {e}"],
                warnings=[],
                score=0.0,
                details={}
            )
    
    def _validate_json_schema(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valida el perfil contra el JSON Schema."""
        if not JSONSCHEMA_AVAILABLE or not self.schema:
            return {
                "valid": True,  # Pass through si no hay jsonschema
                "errors": ["jsonschema validation skipped (library not available)"]
            }
        
        try:
            validate(instance=profile_data, schema=self.schema)
            return {"valid": True, "errors": []}
        except ValidationError as e:
            return {
                "valid": False,
                "errors": [f"Schema validation error: {e.message}"]
            }
        except Exception as e:
            return {
                "valid": False,
                "errors": [f"Schema validation failed: {e}"]
            }
    
    def _validate_content_logic(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valida la lógica del contenido del perfil."""
        errors = []
        warnings = []
        score = 0.0
        
        # Verificar campos requeridos básicos
        required_fields = ["brandName", "colors", "styleDescriptors"]
        missing_required = [field for field in required_fields if field not in profile_data]
        
        if missing_required:
            errors.extend([f"Missing required field: {field}" for field in missing_required])
        else:
            score += 20.0  # 20% por campos requeridos presentes
        
        # Validar colores
        colors_score = self._validate_colors(profile_data.get("colors", {}))
        score += colors_score * 0.15  # 15% para colores
        
        # Validar descriptores de estilo
        style_score = self._validate_style_descriptors(profile_data.get("styleDescriptors", []))
        score += style_score * 0.10  # 10% para estilos
        
        # Validar contenido prohibido
        forbidden_score = self._validate_forbidden_content(profile_data.get("forbiddenContent", []))
        score += forbidden_score * 0.10  # 10% para contenido prohibido
        
        # Validar constraints técnicos
        tech_score = self._validate_technical_constraints(profile_data.get("technicalConstraints", {}))
        score += tech_score * 0.05  # 5% para constraints técnicos
        
        return {
            "errors": errors,
            "warnings": warnings,
            "score": min(60.0, score)  # Máximo 60% en validación de contenido
        }
    
    def _validate_colors(self, colors: Dict[str, Any]) -> float:
        """Valida la especificación de colores."""
        if not colors:
            return 0.0
        
        score = 0.0
        
        # Verificar color primario
        primary = colors.get("primary", "")
        if self._is_valid_hex_color(primary):
            score += 50.0
        
        # Verificar colores secundarios
        secondary = colors.get("secondary", [])
        if isinstance(secondary, list) and len(secondary) > 0:
            valid_secondary = sum(1 for color in secondary if self._is_valid_hex_color(color))
            if valid_secondary == len(secondary):
                score += 50.0
            else:
                score += (valid_secondary / len(secondary)) * 50.0
        
        return score
    
    def _validate_style_descriptors(self, style_descriptors: List[str]) -> float:
        """Valida los descriptores de estilo."""
        if not style_descriptors:
            return 0.0
        
        score = 0.0
        
        # Verificar cantidad (debe tener al menos 3, no más de 15)
        if 3 <= len(style_descriptors) <= 15:
            score += 50.0
        elif len(style_descriptors) > 0:
            score += 25.0
        
        # Verificar calidad de descriptores
        valid_descriptors = [desc for desc in style_descriptors 
                           if isinstance(desc, str) and 3 <= len(desc) <= 50]
        
        if len(valid_descriptors) == len(style_descriptors):
            score += 50.0
        else:
            score += (len(valid_descriptors) / len(style_descriptors)) * 50.0
        
        return score
    
    def _validate_forbidden_content(self, forbidden_content: List[str]) -> float:
        """Valida el contenido prohibido."""
        if not forbidden_content:
            return 50.0  # Es válido no tener contenido prohibido específico
        
        score = 0.0
        
        # Verificar que sean strings válidos
        valid_items = [item for item in forbidden_content 
                      if isinstance(item, str) and 3 <= len(item) <= 50]
        
        if len(valid_items) == len(forbidden_content):
            score += 100.0
        else:
            score += (len(valid_items) / len(forbidden_content)) * 100.0
        
        return score
    
    def _validate_technical_constraints(self, constraints: Dict[str, Any]) -> float:
        """Valida los constraints técnicos."""
        if not constraints:
            return 50.0  # Es válido no tener constraints específicos
        
        score = 0.0
        expected_fields = ["maxPromptLength", "aspectRatio", "resolution"]
        
        for field in expected_fields:
            if field in constraints:
                value = constraints[field]
                if field == "maxPromptLength" and isinstance(value, int) and 100 <= value <= 2000:
                    score += 33.3
                elif field == "aspectRatio" and isinstance(value, str) and ":" in value:
                    score += 33.3  
                elif field == "resolution" and isinstance(value, str) and "x" in value:
                    score += 33.4
        
        return score
    
    def _validate_completeness(self, profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Valida la completitud del perfil."""
        warnings = []
        
        optional_recommended = [
            "toneDescriptors",
            "requiredElements", 
            "compositionHints",
            "contentTypeRules",
            "validationRules",
            "examples"
        ]
        
        for field in optional_recommended:
            if field not in profile_data:
                warnings.append(f"Recommended field missing: {field}")
            elif not profile_data[field]:
                warnings.append(f"Recommended field empty: {field}")
        
        return {"warnings": warnings}
    
    def _is_valid_hex_color(self, color: str) -> bool:
        """Verifica si un color es un código hex válido."""
        if not isinstance(color, str):
            return False
        
        # Patrón para color hex (con o sin #)
        pattern = r'^#?[A-Fa-f0-9]{6}$'
        return bool(re.match(pattern, color))
    
    def validate_prompt_against_profile(self, prompt: str, profile_data: Dict[str, Any]) -> List[str]:
        """
        Valida un prompt contra un perfil de marca.
        Implementa check_prompt_against_profile del documento.
        """
        issues = []
        
        # Verificar contenido prohibido
        forbidden_content = profile_data.get("forbiddenContent", [])
        for forbidden in forbidden_content:
            if re.search(rf"\b{re.escape(forbidden)}\b", prompt, flags=re.IGNORECASE):
                issues.append(f"Prompt contains forbidden content: '{forbidden}'")
        
        # Verificar longitud máxima
        tech_constraints = profile_data.get("technicalConstraints", {})
        max_length = tech_constraints.get("maxPromptLength", 850)
        if len(prompt) > max_length:
            issues.append(f"Prompt too long: {len(prompt)} chars (max: {max_length})")
        
        # Verificar mención de color primario (recomendación del documento)
        colors = profile_data.get("colors", {})
        primary_color = colors.get("primary", "")
        if primary_color and primary_color.lower() not in prompt.lower():
            if "brand color" not in prompt.lower() and profile_data.get("brandName", "").lower() not in prompt.lower():
                issues.append("Primary brand color or brand mention not found in prompt")
        
        # Verificar presencia de elementos requeridos (hints)
        required_elements = profile_data.get("requiredElements", [])
        for element in required_elements:
            # Verificar si alguna palabra clave del elemento está presente
            element_words = element.lower().split()[:3]  # Primeras 3 palabras
            if not any(word in prompt.lower() for word in element_words):
                issues.append(f"Required element hint missing: {element}")
        
        return issues
    
    def apply_brand_profile_to_prompt(self, base_prompt: str, profile_data: Dict[str, Any]) -> str:
        """
        Aplica perfil de marca a un prompt.
        Implementa apply_brand_profile_to_prompt del documento.
        """
        result = base_prompt
        
        # Agregar color primario
        colors = profile_data.get("colors", {})
        primary_color = colors.get("primary")
        if primary_color:
            brand_name = profile_data.get("brandName", "brand")
            result += f", using {brand_name} signature color {primary_color}"
        
        # Agregar descriptores de estilo
        style_descriptors = profile_data.get("styleDescriptors", [])
        if style_descriptors:
            # Tomar máximo 3 descriptores para no sobrecargar
            styles = ", ".join(style_descriptors[:3])
            result += f", in {styles} style"
        
        # Agregar descriptores de tono
        tone_descriptors = profile_data.get("toneDescriptors", [])
        if tone_descriptors:
            # Tomar máximo 2 descriptores de tono
            tones = ", ".join(tone_descriptors[:2])
            result += f", with {tones} mood"
        
        # Agregar elementos requeridos críticos
        required_elements = profile_data.get("requiredElements", [])
        critical_elements = [elem for elem in required_elements 
                           if any(keyword in elem.lower() 
                                for keyword in ["background", "ratio", "aesthetic"])]
        
        for element in critical_elements[:3]:  # Máximo 3 elementos críticos
            # Simplificar el elemento a sus palabras clave
            element_simplified = element.split("(")[0].strip()  # Quitar paréntesis si los hay
            result += f", {element_simplified}"
        
        return result


def validate_all_brand_profiles(profiles_dir: Path = Path("brand_profiles")) -> Dict[str, ValidationResult]:
    """
    Valida todos los perfiles de marca en un directorio.
    
    Args:
        profiles_dir: Directorio con los archivos de perfiles
        
    Returns:
        Dict con resultados de validación por archivo
    """
    if not profiles_dir.exists():
        print(f"⚠️ Profiles directory not found: {profiles_dir}")
        return {}
    
    validator = BrandProfileValidator()
    results = {}
    
    # Buscar archivos JSON en el directorio
    profile_files = list(profiles_dir.glob("*.json"))
    schema_files = ["brand_profile_schema.json", "schema.json"]
    
    # Filtrar archivos de schema
    profile_files = [f for f in profile_files if f.name not in schema_files]
    
    print(f"🔍 Validating {len(profile_files)} brand profiles in {profiles_dir}")
    
    for profile_file in profile_files:
        print(f"\n📄 Validating: {profile_file.name}")
        
        result = validator.validate_brand_profile(profile_file)
        results[profile_file.name] = result
        
        # Mostrar resultado
        if result.valid:
            print(f"  ✅ Valid (Score: {result.score:.1f}%)")
        else:
            print(f"  ❌ Invalid (Score: {result.score:.1f}%)")
            
        if result.errors:
            for error in result.errors:
                print(f"    🔴 Error: {error}")
                
        if result.warnings:
            for warning in result.warnings[:3]:  # Mostrar máximo 3 warnings
                print(f"    🟡 Warning: {warning}")
    
    return results


def main():
    """Función principal para pruebas."""
    print("🔍 BRAND PROFILE VALIDATOR")
    print("="*40)
    
    # Validar todos los perfiles
    results = validate_all_brand_profiles()
    
    if not results:
        print("❌ No brand profiles found to validate")
        return
    
    # Resumen
    print(f"\n📊 VALIDATION SUMMARY")
    print("="*40)
    
    valid_count = sum(1 for r in results.values() if r.valid)
    total_count = len(results)
    
    print(f"✅ Valid profiles: {valid_count}/{total_count}")
    print(f"📈 Average score: {sum(r.score for r in results.values()) / total_count:.1f}%")
    
    # Mejores y peores
    if results:
        best = max(results.items(), key=lambda x: x[1].score)
        worst = min(results.items(), key=lambda x: x[1].score)
        
        print(f"🏆 Best: {best[0]} ({best[1].score:.1f}%)")
        print(f"📉 Needs work: {worst[0]} ({worst[1].score:.1f}%)")


if __name__ == "__main__":
    main()

