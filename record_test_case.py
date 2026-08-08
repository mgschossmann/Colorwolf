#!/usr/bin/env python3
import threading
import json

from common.argument_parsing import create_argument_parser, initialize_settings

from engine import main_loop
import engine.pipeline
import engine.io_setup
from engine.local_queue_feedback_recorder import LocalQueueFeedbackRecorder
from testing.test_case_recording_model_player import TestCaseRecordingModelPlayer
from testing.test_case_recording_feedback_recorder import TestCaseRecordingFeedbackRecorder
from testing.test_case_recorder import TestCaseRecorder

def main():
    parser = create_argument_parser()
    parser.add_argument(
        "-o",
        dest="output",
        type=str,
        required=True,
        help="File to write recorded test case to"
    )
    args = parser.parse_args()
    initial_settings = initialize_settings(args)

    import editor.pipeline
    import editor.io_setup
    from editor.gtk_ui.editor_ui import EditorUI
    from editor.local_queue_model_recorder import LocalQueueModelRecorder
    from editor.local_queue_feedback_player import LocalQueueFeedbackPlayer

    pipeline = None
    if args.pipeline:
        pipeline = editor.pipeline.Pipeline.load_from_file(args.pipeline)
        if pipeline is None:
            print("failed to load pipeline")

    engine_io_setup = engine.io_setup.IOSetup(**initial_settings)

    ml = main_loop.MainLoop(
        args.execution_frequency,
        None,
        engine_io_setup,
        backend="python" if args.backend_python else "nsvm",
        print_timings=False
    )


    ml_thread = threading.Thread(target=ml.run)

    editor_io_setup = editor.io_setup.IOSetup(**initial_settings)

    with TestCaseRecorder() as test_case_recorder:
        with TestCaseRecordingModelPlayer(test_case_recorder, ml, ml.model) as model_player:
            with LocalQueueFeedbackPlayer() as feedback_player:
                model_recorder = LocalQueueModelRecorder(model_player.queue)
                original_feedback_recorder = LocalQueueFeedbackRecorder(feedback_player.queue)
                feedback_recorder = TestCaseRecordingFeedbackRecorder(test_case_recorder, original_feedback_recorder)
                pe = EditorUI(pipeline, editor_io_setup, model_recorder)
                feedback_player.initialize(pe)
                ml.set_feedback_recorder(feedback_recorder)

                if pipeline is None:
                    pe.reset_pipeline()

                ml_thread.start()
                pe.run()
                ml_thread.join()

    with open(args.output, "w") as output_file:
        json.dump(test_case_recorder.events, output_file)


if __name__ == "__main__":
    main()
