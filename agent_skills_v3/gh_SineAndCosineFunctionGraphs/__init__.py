from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

SKILL_ID = 'gh_SineAndCosineFunctionGraphs'
GENERATOR_KEYS = ['src_2101380', 'src_2101381', 'src_2101382', 'src_2101383', 'src_2101384', 'src_2101385', 'src_2101386', 'src_2101387', 'src_2101388', 'src_2101389', 'src_2101390', 'src_2101391', 'src_2101392', 'src_2101393', 'src_2101394', 'src_2101395', 'src_2101396', 'src_2101397', 'src_2101398', 'src_2101399', 'src_2101400', 'src_2101401', 'src_2101403', 'src_2101404', 'src_2101405', 'src_2101406', 'src_2101407', 'src_2101408', 'src_2101409', 'src_2101410', 'src_2101411', 'src_2101412', 'src_2101413', 'src_2101414', 'src_2101415', 'src_2101416', 'src_2101417']
GENERATOR_SPECS = [{'textbook_example_id': 2101380, 'component_id': 'src_2101380', 'generator_key': 'src_2101380', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_translate_draw_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101380, 'source_order': 2101380, 'sampling_weight': 1.0}, {'textbook_example_id': 2101381, 'component_id': 'src_2101381', 'generator_key': 'src_2101381', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u02_translation_equivalence_select', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101381, 'source_order': 2101381, 'sampling_weight': 1.0}, {'textbook_example_id': 2101382, 'component_id': 'src_2101382', 'generator_key': 'src_2101382', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_reverse_right_phase_from_graph', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101382, 'source_order': 2101382, 'sampling_weight': 1.0}, {'textbook_example_id': 2101383, 'component_id': 'src_2101383', 'generator_key': 'src_2101383', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_stretch_draw_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101383, 'source_order': 2101383, 'sampling_weight': 1.0}, {'textbook_example_id': 2101384, 'component_id': 'src_2101384', 'generator_key': 'src_2101384', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_forward_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101384, 'source_order': 2101384, 'sampling_weight': 1.0}, {'textbook_example_id': 2101385, 'component_id': 'src_2101385', 'generator_key': 'src_2101385', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_reverse_amp_and_frequency_from_graph', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101385, 'source_order': 2101385, 'sampling_weight': 1.0}, {'textbook_example_id': 2101386, 'component_id': 'src_2101386', 'generator_key': 'src_2101386', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_stretch_and_both_shifts_draw', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101386, 'source_order': 2101386, 'sampling_weight': 1.0}, {'textbook_example_id': 2101387, 'component_id': 'src_2101387', 'generator_key': 'src_2101387', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_read_graph_fit_model', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101387, 'source_order': 2101387, 'sampling_weight': 1.0}, {'textbook_example_id': 2101388, 'component_id': 'src_2101388', 'generator_key': 'src_2101388', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_compare_sine_values', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101388, 'source_order': 2101388, 'sampling_weight': 1.0}, {'textbook_example_id': 2101389, 'component_id': 'src_2101389', 'generator_key': 'src_2101389', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_equation_candidate_and_count', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101389, 'source_order': 2101389, 'sampling_weight': 1.0}, {'textbook_example_id': 2101390, 'component_id': 'src_2101390', 'generator_key': 'src_2101390', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u02_sine_basic_properties', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101390, 'source_order': 2101390, 'sampling_weight': 1.0}, {'textbook_example_id': 2101391, 'component_id': 'src_2101391', 'generator_key': 'src_2101391', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_translate_draw_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101391, 'source_order': 2101391, 'sampling_weight': 1.0}, {'textbook_example_id': 2101392, 'component_id': 'src_2101392', 'generator_key': 'src_2101392', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u02_translation_equivalence_select', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101392, 'source_order': 2101392, 'sampling_weight': 1.0}, {'textbook_example_id': 2101393, 'component_id': 'src_2101393', 'generator_key': 'src_2101393', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_reverse_left_phase_from_graph', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101393, 'source_order': 2101393, 'sampling_weight': 1.0}, {'textbook_example_id': 2101394, 'component_id': 'src_2101394', 'generator_key': 'src_2101394', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_stretch_draw_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101394, 'source_order': 2101394, 'sampling_weight': 1.0}, {'textbook_example_id': 2101395, 'component_id': 'src_2101395', 'generator_key': 'src_2101395', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_reverse_frequency_from_period', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101395, 'source_order': 2101395, 'sampling_weight': 1.0}, {'textbook_example_id': 2101396, 'component_id': 'src_2101396', 'generator_key': 'src_2101396', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_reverse_frequency_only_from_graph', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101396, 'source_order': 2101396, 'sampling_weight': 1.0}, {'textbook_example_id': 2101397, 'component_id': 'src_2101397', 'generator_key': 'src_2101397', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_stretch_and_vertical_shift_draw', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101397, 'source_order': 2101397, 'sampling_weight': 1.0}, {'textbook_example_id': 2101398, 'component_id': 'src_2101398', 'generator_key': 'src_2101398', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_physical_rotation_model', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101398, 'source_order': 2101398, 'sampling_weight': 1.0}, {'textbook_example_id': 2101399, 'component_id': 'src_2101399', 'generator_key': 'src_2101399', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_cosine_draw_period_amp', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101399, 'source_order': 2101399, 'sampling_weight': 1.0}, {'textbook_example_id': 2101400, 'component_id': 'src_2101400', 'generator_key': 'src_2101400', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_compare_cosine_values', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101400, 'source_order': 2101400, 'sampling_weight': 1.0}, {'textbook_example_id': 2101401, 'component_id': 'src_2101401', 'generator_key': 'src_2101401', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_count_graph_intersections', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101401, 'source_order': 2101401, 'sampling_weight': 1.0}, {'textbook_example_id': 2101403, 'component_id': 'src_2101403', 'generator_key': 'src_2101403', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u02_worksheet_01_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'choice_label', 'display_order': 2101403, 'source_order': 2101403, 'sampling_weight': 1.0}, {'textbook_example_id': 2101404, 'component_id': 'src_2101404', 'generator_key': 'src_2101404', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u02_worksheet_02_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'choice_label', 'display_order': 2101404, 'source_order': 2101404, 'sampling_weight': 1.0}, {'textbook_example_id': 2101405, 'component_id': 'src_2101405', 'generator_key': 'src_2101405', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u02_worksheet_03_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'choice_label', 'display_order': 2101405, 'source_order': 2101405, 'sampling_weight': 1.0}, {'textbook_example_id': 2101406, 'component_id': 'src_2101406', 'generator_key': 'src_2101406', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u02_worksheet_04_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'choice_label', 'display_order': 2101406, 'source_order': 2101406, 'sampling_weight': 1.0}, {'textbook_example_id': 2101407, 'component_id': 'src_2101407', 'generator_key': 'src_2101407', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u02_worksheet_06_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101407, 'source_order': 2101407, 'sampling_weight': 1.0}, {'textbook_example_id': 2101408, 'component_id': 'src_2101408', 'generator_key': 'src_2101408', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_07_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101408, 'source_order': 2101408, 'sampling_weight': 1.0}, {'textbook_example_id': 2101409, 'component_id': 'src_2101409', 'generator_key': 'src_2101409', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u02_worksheet_08_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101409, 'source_order': 2101409, 'sampling_weight': 1.0}, {'textbook_example_id': 2101410, 'component_id': 'src_2101410', 'generator_key': 'src_2101410', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_09_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101410, 'source_order': 2101410, 'sampling_weight': 1.0}, {'textbook_example_id': 2101411, 'component_id': 'src_2101411', 'generator_key': 'src_2101411', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_10_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101411, 'source_order': 2101411, 'sampling_weight': 1.0}, {'textbook_example_id': 2101412, 'component_id': 'src_2101412', 'generator_key': 'src_2101412', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_11_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101412, 'source_order': 2101412, 'sampling_weight': 1.0}, {'textbook_example_id': 2101413, 'component_id': 'src_2101413', 'generator_key': 'src_2101413', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_12_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101413, 'source_order': 2101413, 'sampling_weight': 1.0}, {'textbook_example_id': 2101414, 'component_id': 'src_2101414', 'generator_key': 'src_2101414', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_13_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101414, 'source_order': 2101414, 'sampling_weight': 1.0}, {'textbook_example_id': 2101415, 'component_id': 'src_2101415', 'generator_key': 'src_2101415', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_14_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101415, 'source_order': 2101415, 'sampling_weight': 1.0}, {'textbook_example_id': 2101416, 'component_id': 'src_2101416', 'generator_key': 'src_2101416', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_15_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101416, 'source_order': 2101416, 'sampling_weight': 1.0}, {'textbook_example_id': 2101417, 'component_id': 'src_2101417', 'generator_key': 'src_2101417', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_17_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101417, 'source_order': 2101417, 'sampling_weight': 1.0}]
_COMPONENT_DISPATCH = {'src_2101380': 'components/src_2101380/generate.py', 'src_2101381': 'components/src_2101381/generate.py', 'src_2101382': 'components/src_2101382/generate.py', 'src_2101383': 'components/src_2101383/generate.py', 'src_2101384': 'components/src_2101384/generate.py', 'src_2101385': 'components/src_2101385/generate.py', 'src_2101386': 'components/src_2101386/generate.py', 'src_2101387': 'components/src_2101387/generate.py', 'src_2101388': 'components/src_2101388/generate.py', 'src_2101389': 'components/src_2101389/generate.py', 'src_2101390': 'components/src_2101390/generate.py', 'src_2101391': 'components/src_2101391/generate.py', 'src_2101392': 'components/src_2101392/generate.py', 'src_2101393': 'components/src_2101393/generate.py', 'src_2101394': 'components/src_2101394/generate.py', 'src_2101395': 'components/src_2101395/generate.py', 'src_2101396': 'components/src_2101396/generate.py', 'src_2101397': 'components/src_2101397/generate.py', 'src_2101398': 'components/src_2101398/generate.py', 'src_2101399': 'components/src_2101399/generate.py', 'src_2101400': 'components/src_2101400/generate.py', 'src_2101401': 'components/src_2101401/generate.py', 'src_2101403': 'components/src_2101403/generate.py', 'src_2101404': 'components/src_2101404/generate.py', 'src_2101405': 'components/src_2101405/generate.py', 'src_2101406': 'components/src_2101406/generate.py', 'src_2101407': 'components/src_2101407/generate.py', 'src_2101408': 'components/src_2101408/generate.py', 'src_2101409': 'components/src_2101409/generate.py', 'src_2101410': 'components/src_2101410/generate.py', 'src_2101411': 'components/src_2101411/generate.py', 'src_2101412': 'components/src_2101412/generate.py', 'src_2101413': 'components/src_2101413/generate.py', 'src_2101414': 'components/src_2101414/generate.py', 'src_2101415': 'components/src_2101415/generate.py', 'src_2101416': 'components/src_2101416/generate.py', 'src_2101417': 'components/src_2101417/generate.py'}
_V3_ROOT = Path(__file__).resolve().parent
_RR_CURSOR = 0
_SHUFFLED_CYCLE = None


def _component_sampling_weight(component_id: str) -> float:
    for row in GENERATOR_SPECS:
        if isinstance(row, dict) and str(row.get("component_id") or "") == component_id:
            return float(row.get("sampling_weight", 1) or 1)
    return 1.0


def _ordered_generator_keys() -> list[str]:
    specs_by_id = {
        str(row.get("component_id") or ""): row
        for row in GENERATOR_SPECS
        if isinstance(row, dict) and str(row.get("component_id") or "")
    }
    return sorted(
        GENERATOR_KEYS,
        key=lambda key: (
            int((specs_by_id.get(key) or {}).get("display_order", 0)),
            int((specs_by_id.get(key) or {}).get("textbook_example_id", 0)),
            key,
        ),
    )


def _load_component_module(component_id: str, module_filename: str) -> Any:
    path = _V3_ROOT / "components" / component_id / module_filename
    module_name = f"v3_{SKILL_ID}_{component_id}_{module_filename.replace('.py', '')}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"component_module_not_found:{component_id}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _pick_component_id(
    seed: int | None = None,
    component_id: str | None = None,
) -> str:
    if component_id and component_id in _COMPONENT_DISPATCH:
        return component_id
    ordered_keys = _ordered_generator_keys()
    if not ordered_keys:
        raise RuntimeError("generator_keys_empty")

    import math
    from functools import reduce

    raw_weights = []
    for key in ordered_keys:
        w = int(_component_sampling_weight(key) or 1)
        raw_weights.append(max(1, w))

    g = reduce(math.gcd, raw_weights) if raw_weights else 1
    normalized_weights = [w // g for w in raw_weights]

    cycle = []
    for key, w in zip(ordered_keys, normalized_weights):
        cycle.extend([key] * w)

    if seed is None:
        global _RR_CURSOR, _SHUFFLED_CYCLE
        if _SHUFFLED_CYCLE is None or _RR_CURSOR >= len(_SHUFFLED_CYCLE):
            import random
            _SHUFFLED_CYCLE = list(cycle)
            random.shuffle(_SHUFFLED_CYCLE)
            _RR_CURSOR = 0
        picked = _SHUFFLED_CYCLE[_RR_CURSOR]
        _RR_CURSOR += 1
        return picked
    else:
        import random
        cycle_len = len(cycle)
        cycle_seed = int(seed) // cycle_len
        shuffled = list(cycle)
        random.Random(cycle_seed).shuffle(shuffled)
        return shuffled[int(seed) % cycle_len]



def _spec_for_component(component_id: str) -> dict[str, Any]:
    for row in GENERATOR_SPECS:
        if isinstance(row, dict) and str(row.get("component_id") or "") == component_id:
            return dict(row)
    return {}


def _minimal_answer_contract(payload: dict[str, Any], spec: dict[str, Any]) -> dict[str, Any]:
    embedded = payload.get("answer_contract")
    if isinstance(embedded, dict) and embedded.get("answer_type"):
        return dict(embedded)
    presentation_mode = str(
        payload.get("presentation_mode")
        or spec.get("presentation_mode")
        or (payload.get("metadata") or {}).get("presentation_mode")
        or "short_answer"
    ).strip()
    answer_type = str(
        payload.get("answer_type")
        or payload.get("answer_value_type")
        or spec.get("answer_type")
        or spec.get("answer_value_type")
        or (payload.get("metadata") or {}).get("answer_type")
        or ("single_choice" if presentation_mode == "single_choice" else "expression")
    ).strip()
    semantic_answer = str(
        payload.get("semantic_answer")
        or (payload.get("metadata") or {}).get("semantic_answer")
        or payload.get("display_answer")
        or payload.get("correct_answer")
        or payload.get("answer")
        or ""
    ).strip()
    if presentation_mode == "single_choice" or answer_type in {"single_choice", "choice", "choice_label"}:
        return {
            "presentation_mode": "single_choice",
            "answer_type": "single_choice",
            "checker": "choice_label_checker",
            "checker_key": "choice_label_checker",
            "answer_equivalence": "choice_label",
            "equivalence": "choice_label",
            "semantic_answer": semantic_answer,
        }
    checker = str(
        spec.get("checker_key")
        or payload.get("checker_key")
        or payload.get("checker_type")
        or payload.get("checker")
        or (payload.get("metadata") or {}).get("checker_key")
        or ""
    ).strip()
    equivalence = str(
        spec.get("equivalence_type")
        or payload.get("equivalence_type")
        or payload.get("answer_equivalence")
        or payload.get("equivalence")
        or (payload.get("metadata") or {}).get("equivalence_type")
        or ""
    ).strip()
    try:
        from core.gencode.answer_contract_gate import _DEFAULT_CONTRACT_BY_ANSWER_TYPE

        default_eq, default_ck = _DEFAULT_CONTRACT_BY_ANSWER_TYPE.get(answer_type, ("", ""))
    except Exception:
        default_eq, default_ck = ("", "")
    if not equivalence:
        equivalence = str(default_eq or "").strip() or "exact_string"
    if not checker:
        checker = str(default_ck or "").strip() or "text_short_checker"
    # Guard: never keep equation checker for non-equation answer types.
    if checker == "linear_equation_equivalent_checker" and answer_type not in {
        "equation",
        "linear_equation",
        "expression",
    }:
        checker = str(default_ck or "").strip() or "text_short_checker"
        equivalence = str(default_eq or "").strip() or equivalence
    return {
        "presentation_mode": presentation_mode or "short_answer",
        "answer_type": answer_type,
        "checker": checker,
        "checker_key": checker,
        "answer_equivalence": equivalence,
        "equivalence": equivalence,
        "semantic_answer": semantic_answer,
    }


def _merge_generator_spec(payload: dict[str, Any], component_id: str) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return payload
    spec = _spec_for_component(component_id)
    out = dict(payload)
    identity_keys = (
        "textbook_example_id",
        "component_id",
        "generator_key",
        "presentation_mode",
        "problem_type_id",
        "source_kind",
        "line_type",
        "display_order",
        "source_order",
        "sampling_weight",
    )
    contract_keys = (
        "answer_type",
        "answer_value_type",
        "checker_key",
        "equivalence_type",
    )
    for key in identity_keys:
        if spec.get(key) is not None:
            out[key] = spec[key]
    for key in contract_keys:
        if spec.get(key) is not None:
            out.setdefault(key, spec[key])
    out.setdefault("component_id", component_id)
    out.setdefault("generator_key", component_id)
    meta = dict(out.get("metadata") or {}) if isinstance(out.get("metadata"), dict) else {}
    for key in (
        "textbook_example_id",
        "component_id",
        "presentation_mode",
        "answer_type",
        "problem_type_id",
        "source_kind",
        "line_type",
        "semantic_answer",
        "checker_key",
        "equivalence_type",
    ):
        if out.get(key) is not None:
            meta.setdefault(key, out.get(key))
        elif spec.get(key) is not None:
            meta.setdefault(key, spec.get(key))
    if out.get("semantic_answer") is not None:
        meta.setdefault("semantic_answer", out.get("semantic_answer"))
    out["metadata"] = meta
    if not isinstance(out.get("answer_contract"), dict) or not out.get("answer_contract"):
        out["answer_contract"] = _minimal_answer_contract(out, spec)
    if out["answer_contract"].get("checker"):
        out["checker"] = out["answer_contract"].get("checker")
        out.setdefault("checker_type", out["answer_contract"].get("checker"))
    if out["answer_contract"].get("answer_equivalence"):
        out["equivalence"] = out["answer_contract"].get("answer_equivalence")
    return out


def generate(
    level: int = 1,
    seed: int | None = None,
    component_id: str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    picked = _pick_component_id(seed=seed, component_id=component_id)
    module = _load_component_module(picked, "generate.py")
    generate_fn = getattr(module, "generate", None)
    if not callable(generate_fn):
        raise RuntimeError(f"component_generate_missing:{picked}")
    payload = generate_fn(level=level, seed=seed, component_id=picked, **kwargs)
    if isinstance(payload, dict):
        if not payload.get("component_id"):
            payload["component_id"] = picked
        return _merge_generator_spec(payload, picked)
    return payload


def check(
    user_answer: Any,
    correct_answer: Any,
    question_payload: dict[str, Any] | None = None,
) -> Any:
    payload = dict(question_payload or {})
    component_id = str(payload.get("component_id") or "")
    if component_id and component_id in _COMPONENT_DISPATCH:
        module = _load_component_module(component_id, "generate.py")
        check_fn = getattr(module, "check", None)
        if callable(check_fn):
            return check_fn(user_answer, correct_answer, payload)
    from core.gencode.runtime_skill_wrapper import check_answer

    return check_answer(user_answer, correct_answer, payload=payload)


def get_hint(step: int, question_payload: dict[str, Any] | None = None) -> str:
    payload = dict(question_payload or {})
    component_id = str(payload.get("component_id") or "")
    if component_id and component_id in _COMPONENT_DISPATCH:
        module = _load_component_module(component_id, "get_hint.py")
        hint_fn = getattr(module, "get_hint", None)
        if callable(hint_fn):
            from inspect import signature

            parameters = signature(hint_fn).parameters
            if "stage" in parameters and "question_payload" not in parameters:
                return str(hint_fn(payload, stage=step) or "")
            return str(hint_fn(step, payload) or "")
    return ""
