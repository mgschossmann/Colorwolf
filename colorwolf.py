#!/usr/bin/env python3
import threading

from common.argument_parsing import create_argument_parser, initialize_settings

from engine import main_loop
import engine.pipeline
import engine.io_setup
from engine.local_queue_model_player import LocalQueueModelPlayer
from engine.local_queue_feedback_recorder import LocalQueueFeedbackRecorder


def main():
    args = create_argument_parser().parse_args()
    initial_settings = initialize_settings(args)

    if not args.headless:
        import editor.pipeline
        import editor.io_setup
        from editor.gtk_ui.editor_ui import EditorUI
        from editor.local_queue_model_recorder import LocalQueueModelRecorder
        from editor.local_queue_feedback_player import LocalQueueFeedbackPlayer

    Pipeline = engine.pipeline.Pipeline if args.headless else editor.pipeline.Pipeline

    pipeline = None
    if args.pipeline:
        pipeline = Pipeline.load_from_file(args.pipeline)
        if pipeline is None:
            print("failed to load pipeline")

    engine_io_setup = engine.io_setup.IOSetup(**initial_settings)

    ml = main_loop.MainLoop(
        args.execution_frequency,
        pipeline if args.headless else None,    # if not headless, the pipeline will be set by editor
        engine_io_setup,
        backend="python" if args.backend_python else "nsvm",
        print_timings=args.headless
    )

    if args.headless:
        ml.run()
    else:
        ml_thread = threading.Thread(target=ml.run)

        editor_io_setup = editor.io_setup.IOSetup(**initial_settings)

        with LocalQueueModelPlayer(ml, ml.model) as model_player:
            with LocalQueueFeedbackPlayer() as feedback_player:
                model_recorder = LocalQueueModelRecorder(model_player.queue)
                feedback_recorder = LocalQueueFeedbackRecorder(feedback_player.queue)
                pe = EditorUI(pipeline, editor_io_setup, model_recorder)
                feedback_player.initialize(pe)
                ml.set_feedback_recorder(feedback_recorder)

                if pipeline is None:
                    pe.reset_pipeline()

                ml_thread.start()
                pe.run()
                ml_thread.join()


if __name__ == "__main__":
    main()
