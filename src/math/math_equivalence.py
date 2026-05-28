"""Math equivalence checking using SymPy."""

from typing import Optional, Tuple
import re
import itertools
from ..utils.logger import setup_logger
from ..utils.data_structures import MathEquivalenceResult

logger = setup_logger(__name__)

try:
    from sympy import sympify, simplify, parse_expr, Eq
    from sympy.parsing.sympy_parser import standard_transformations, implicit_multiplication_application
    from sympy.parsing.latex import parse_latex
    SYMPY_AVAILABLE = True
except ImportError:
    SYMPY_AVAILABLE = False
    logger.warning("SymPy not available")


class MathEquivalenceChecker:
    """Check mathematical equivalence of expressions."""
    
    def __init__(self, timeout: int = 5):
        """
        Initialize math equivalence checker.
        
        Args:
            timeout: Timeout for symbolic computation in seconds
        """
        self.timeout = timeout
        if not SYMPY_AVAILABLE:
            logger.warning("SymPy not available")
    
    def check_equivalence(
        self, 
        teacher_expr: str, 
        student_expr: str
    ) -> MathEquivalenceResult:
        """
        Check if two mathematical expressions are equivalent.
        Supports algebra, equations, spelling typos, and implicit syntax.
        
        Args:
            teacher_expr: Teacher's expression (LaTeX or text)
            student_expr: Student's expression (LaTeX or text)
            
        Returns:
            MathEquivalenceResult object
        """
        if not SYMPY_AVAILABLE:
            logger.warning("SymPy not available, cannot check equivalence")
            return MathEquivalenceResult(
                is_equivalent=False,
                teacher_expr=teacher_expr,
                student_expr=student_expr,
                error="SymPy not available"
            )
        
        try:
            # 1. Parse expressions
            teacher_parsed = self._parse_expression(teacher_expr)
            student_parsed = self._parse_expression(student_expr)
            
            if teacher_parsed is None or student_parsed is None:
                return MathEquivalenceResult(
                    is_equivalent=False,
                    teacher_expr=teacher_expr,
                    student_expr=student_expr,
                    error="Could not parse one or both expressions"
                )
            
            # 2. Check equivalence
            is_equivalent = self._evaluate_equivalence(teacher_parsed, student_parsed)
            
            # 3. Fallback: check isomorphic variable mapping (handles typos/substitutions like X vs x, y vs x)
            if not is_equivalent:
                is_equivalent = self._check_isomorphic_equivalence(teacher_parsed, student_parsed)
                if is_equivalent:
                    logger.info(f"Isomorphic equivalence succeeded between variables")
            
            logger.info(f"Equivalence check: {teacher_expr} == {student_expr} -> {is_equivalent}")
            
            return MathEquivalenceResult(
                is_equivalent=is_equivalent,
                teacher_expr=str(teacher_parsed),
                student_expr=str(student_parsed),
                error=None
            )
        
        except Exception as e:
            logger.error(f"Error checking equivalence: {e}")
            return MathEquivalenceResult(
                is_equivalent=False,
                teacher_expr=teacher_expr,
                student_expr=student_expr,
                error=str(e)
            )
            
    def _evaluate_equivalence(self, teacher_parsed, student_parsed) -> bool:
        """Evaluate equivalence between equations or expressions."""
        try:
            # Case A: Both are equations (Eq objects)
            if isinstance(teacher_parsed, Eq) and isinstance(student_parsed, Eq):
                # Compare both sides restructured: Eq(A, B) -> A - B
                diff = simplify((teacher_parsed.lhs - teacher_parsed.rhs) - (student_parsed.lhs - student_parsed.rhs))
                return diff == 0
                
            # Case B: One is an equation and the other is an expression
            # e.g., teacher wrote 'y = 2x + 1' and student wrote '2x + 1'
            elif isinstance(teacher_parsed, Eq) and not isinstance(student_parsed, Eq):
                # Try matching RHS or LHS of equation
                return simplify(teacher_parsed.rhs - student_parsed) == 0 or simplify(teacher_parsed.lhs - student_parsed) == 0
                
            elif isinstance(student_parsed, Eq) and not isinstance(teacher_parsed, Eq):
                # Try matching RHS or LHS of equation
                return simplify(student_parsed.rhs - teacher_parsed) == 0 or simplify(student_parsed.lhs - teacher_parsed) == 0
                
            # Case C: Both are simple expressions
            else:
                diff = simplify(teacher_parsed - student_parsed)
                return diff == 0
        except Exception as e:
            logger.warning(f"Equivalence evaluation failure: {e}")
            return False

    def _check_isomorphic_equivalence(self, teacher_parsed, student_parsed) -> bool:
        """
        Check if two expressions have structurally equivalent logic by mapping variables.
        Resolves case swaps (X vs x), variables substitutions (y vs x) or typos.
        """
        try:
            # Unpack equations into expressions to simplify free symbol mappings
            t_expr = (teacher_parsed.lhs - teacher_parsed.rhs) if isinstance(teacher_parsed, Eq) else teacher_parsed
            s_expr = (student_parsed.lhs - student_parsed.rhs) if isinstance(student_parsed, Eq) else student_parsed
            
            t_symbols = list(t_expr.free_symbols)
            s_symbols = list(s_expr.free_symbols)
            
            if len(t_symbols) != len(s_symbols) or len(t_symbols) == 0:
                return False
                
            # Check all permutations of mapping student variables to teacher variables
            for perm in itertools.permutations(t_symbols):
                mapping = dict(zip(s_symbols, perm))
                subbed_student = s_expr.subs(mapping)
                if simplify(t_expr - subbed_student) == 0:
                    return True
            return False
        except Exception as e:
            logger.warning(f"Isomorphic variable matching failed: {e}")
            return False

    @staticmethod
    def _parse_expression(expr: str):
        """
        Parse expression from text or LaTeX using multiple fallbacks and transformations.
        
        Args:
            expr: Expression string
            
        Returns:
            Parsed SymPy expression or None
        """
        if not expr or not isinstance(expr, str):
            return None
        
        expr = expr.strip()
        
        # Pre-process string to clean up obvious mathematical symbols
        expr = expr.replace('\,', '')  # Remove LaTeX spacer spaces
        expr = expr.replace('\\quad', '')
        expr = expr.replace('\\text', '') # Remove textual labels inside LaTeX
        expr = re.sub(r'\\(?:left|right)', '', expr) # strip \left and \right
        
        # Setup parsing transformations including implicit multiplication support
        # This converts '2x' -> '2*x' and '3(x+1)' -> '3*(x+1)' automatically!
        transformations = standard_transformations + (implicit_multiplication_application,)
        
        # Parsing strategies ordered logically
        parsing_methods = [
            # 1. LaTeX parser (Try first if it looks like latex containing backslashes or operators)
            lambda x: parse_latex(x) if ('\\' in x or '^' in x or '_' in x) else None,
            # 2. Advanced expression parser with implicit multiplication
            lambda x: parse_expr(x, transformations=transformations),
            # 3. Standard Sympy sympify
            lambda x: sympify(x),
            # 4. Final attempt with parse_latex regardless of backslashes
            lambda x: parse_latex(x)
        ]
        
        for method in parsing_methods:
            try:
                result = method(expr)
                if result is not None:
                    return result
            except Exception:
                continue
        
        logger.warning(f"Could not parse expression: {expr}")
        return None
