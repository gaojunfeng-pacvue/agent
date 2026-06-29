import logging
import logging.config

import utils.config_utils as configutil


def configure_logging():
    logging.config.dictConfig(
        {
            'version': 1,
            'disable_existing_loggers': False,
            'formatters': {
                'pacvue_qa_env_data_sync': {
                    'format': '%(asctime)s - [%(levelname)s] %(name)s: %(message)s',
                },
            },
            'handlers': {
                'console': {
                    'class': 'logging.StreamHandler',
                    'formatter': 'pacvue_qa_env_data_sync',
                    'stream': 'ext://sys.stdout',
                },
            },
            'loggers': configutil.get('loggers')

        }
    )


configure_logging()


def logger(name):
    return logging.getLogger(name)
