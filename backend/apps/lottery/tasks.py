import logging

from celery import shared_task

from .services import LotteryService

logger = logging.getLogger(__name__)


@shared_task
def check_and_draw_expired_lotteries():
    """
    Periodic task to check for lotteries that have ended and conduct draws.
    Should be scheduled to run every minute.
    """
    logger.info('Checking for expired lotteries...')

    results = LotteryService.check_and_draw_expired_lotteries()

    if results:
        logger.info(f'Processed {len(results)} lottery draws: {results}')
    else:
        logger.info('No lotteries to draw')

    return results


@shared_task
def conduct_lottery_draw(lottery_id):
    """
    Task to conduct draw for a specific lottery.
    Can be called manually or by the periodic task.
    """
    from .models import Lottery

    try:
        lottery = Lottery.objects.get(id=lottery_id)
        success, result = LotteryService.conduct_draw(lottery)

        if success:
            logger.info(f'Lottery {lottery_id} draw completed. Winner: {result.user.email}')
            return {
                'success': True,
                'lottery_id': str(lottery_id),
                'winner_email': result.user.email,
                'winning_ticket': result.ticket_number
            }
        else:
            logger.warning(f'Lottery {lottery_id} draw failed: {result}')
            return {
                'success': False,
                'lottery_id': str(lottery_id),
                'error': result
            }

    except Lottery.DoesNotExist:
        logger.error(f'Lottery {lottery_id} not found')
        return {
            'success': False,
            'lottery_id': str(lottery_id),
            'error': 'Lottery not found'
        }
    except Exception as e:
        logger.exception(f'Error conducting lottery draw: {e}')
        return {
            'success': False,
            'lottery_id': str(lottery_id),
            'error': str(e)
        }
