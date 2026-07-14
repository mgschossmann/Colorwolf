#!/usr/bin/env python3
import threading

from common.argument_parsing import create_argument_parser, initialize_settings

from engine import main_loop
import engine.pipeline
import engine.io_setup
import engine.nodes # this import currently ensures correct initialization of BaseNode.all_node_classes_by_id
from engine.model_player import ModelPlayer


def main():
    args = create_argument_parser().parse_args()
    initial_settings = initialize_settings(args)

    if not args.headless:
        import editor.pipeline
        import editor.io_setup
        import editor.nodes # this import currently ensures correct initialization of BaseNode.all_node_classes_by_id
        from editor.gtk_ui.editor_ui import EditorUI
        from editor.local_queue_model_recorder import LocalQueueModelRecorder
        from editor.feedback_player import FeedbackPlayer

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

        with ModelPlayer(ml, ml.model) as model_player:
            with FeedbackPlayer() as feedback_player:
                recorder = LocalQueueModelRecorder(model_player.queue)
                pe = EditorUI(pipeline, editor_io_setup, recorder)
                feedback_player.initialize(pe)
                ml.set_feedback_queue(feedback_player.queue)

                if pipeline is None:
                    pe.reset_pipeline()

                ml_thread.start()
                pe.run()
                ml_thread.join()


if __name__ == "__main__":
    main()
