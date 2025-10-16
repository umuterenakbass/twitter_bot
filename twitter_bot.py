"""Simple Twitter bot

Features (dry-run by default):
- follow_back(): follows users who follow you but you don't follow back
- engage_with_keywords(keywords): searches recent tweets containing keywords and favorites+retweets them
- reply_to_keyword(keyword, reply_text): listens to recent tweets with the keyword and replies

Safety: By default DRY_RUN = True so the script will only print actions instead of performing them.

Usage:
- Set environment variables TW_CONSUMER_KEY, TW_CONSUMER_SECRET, TW_ACCESS_TOKEN, TW_ACCESS_TOKEN_SECRET
  or edit the fallback values below.
- Run: python twitter_bot.py

Note: This is a simple example. For production use implement rate-limit handling, storage (to avoid duplicate replies), error handling, and run as a scheduled job.
"""

import os
import time
from typing import List, Optional

import tweepy
try:
	# optional dependency that loads a .env file into environment variables
	from dotenv import load_dotenv
	load_dotenv()
except Exception:
	# if python-dotenv is not installed it's fine; env vars can still be present
	pass

# ---------- Configuration ----------
# Set DRY_RUN=True to avoid making real API calls while testing.
DRY_RUN = True

# Try environment variables first. If not present, you can hardcode (not recommended).
CONSUMER_KEY = os.getenv('TW_CONSUMER_KEY', '')
CONSUMER_SECRET = os.getenv('TW_CONSUMER_SECRET', '')
ACCESS_TOKEN = os.getenv('TW_ACCESS_TOKEN', '')
ACCESS_TOKEN_SECRET = os.getenv('TW_ACCESS_TOKEN_SECRET', '')

# Small helper to require credentials
def require_credentials():
	if not (CONSUMER_KEY and CONSUMER_SECRET and ACCESS_TOKEN and ACCESS_TOKEN_SECRET):
		raise RuntimeError(
			'Twitter credentials not set. Export TW_CONSUMER_KEY, TW_CONSUMER_SECRET, TW_ACCESS_TOKEN, TW_ACCESS_TOKEN_SECRET'
		)

# ---------- Twitter client setup ----------

def create_api() -> Optional[tweepy.API]:
	"""Create and return a tweepy API object.

	If DRY_RUN is True and credentials are not set, return None to allow simulated runs.
	"""
	# If in dry-run and no credentials, skip creating the real API so user can test locally
	if DRY_RUN and not (CONSUMER_KEY and CONSUMER_SECRET and ACCESS_TOKEN and ACCESS_TOKEN_SECRET):
		print('No credentials found but DRY_RUN=True — running in simulation mode.')
		return None

	require_credentials()
	auth = tweepy.OAuthHandler(CONSUMER_KEY, CONSUMER_SECRET)
	auth.set_access_token(ACCESS_TOKEN, ACCESS_TOKEN_SECRET)
	api = tweepy.API(auth, wait_on_rate_limit=True, wait_on_rate_limit_notify=False)
	# verify credentials
	user = api.verify_credentials()
	if user is None:
		raise RuntimeError('Authentication failed. Check credentials.')
	print(f'Authenticated as: {user.screen_name}')
	return api

# ---------- Bot behaviors ----------

def follow_back(api: Optional[tweepy.API], limit: int = 50):
	"""Follow everyone who follows you but you don't follow back yet.

	- limit: maximum users to process in one run to avoid large loops.
	"""
	if api is None:
		# Simulation: show a few sample follow actions so user can see output without keys
		print(f'[SIMULATION] Would follow back up to {limit} users (no API client).')
		for i in range(min(5, limit)):
			print(f'[SIMULATION] Would follow user id: {1000 + i}')
		return

	me = api.verify_credentials()
	my_id = me.id

	# Fetch followers and friends (people you follow). We only take ids for performance.
	followers = set(api.followers_ids(user_id=my_id))
	friends = set(api.friends_ids(user_id=my_id))

	to_follow = list(followers - friends)
	print(f'Found {len(to_follow)} users to follow back (processing up to {limit}).')

	count = 0
	for user_id in to_follow[:limit]:
		try:
			if DRY_RUN:
				print(f'[DRY RUN] Would follow user id: {user_id}')
			else:
				api.create_friendship(user_id)
				print(f'Followed: {user_id}')
			count += 1
			time.sleep(1)  # small delay to be gentle with API
		except Exception as e:
			print('Error following', user_id, e)
	print(f'Follow-back finished. Followed {count} users (dry_run={DRY_RUN}).')


def engage_with_keywords(api: Optional[tweepy.API], keywords: List[str], limit: int = 20):
	"""Search recent tweets for any of the keywords, favorite and retweet them.

	- keywords: list of strings; tweets matching any keyword will be processed.
	- limit: maximum number of tweets to process per keyword.
	"""
	query = ' OR '.join(keywords) + ' -filter:retweets'
	print('Searching for:', query)

	if api is None:
		print(f'[SIMULATION] Would search for:"{query}" and engage with up to {limit} tweets (no API).')
		for i in range(min(5, limit)):
			print(f'[SIMULATION] Found tweet id: {2000 + i} matching {keywords[i % len(keywords)]}')
		return

	try:
		# Tweepy Cursor for search
		for tweet in tweepy.Cursor(api.search, q=query, lang='en', tweet_mode='extended').items(limit):
			tweet_id = tweet.id
			user = tweet.user.screen_name
			print(f'Found tweet by @{user}: {tweet_id}')
			try:
				if DRY_RUN:
					print(f'[DRY RUN] Would like tweet {tweet_id} and retweet it')
				else:
					api.create_favorite(tweet_id)
					api.retweet(tweet_id)
					print(f'Liked and retweeted {tweet_id}')
				time.sleep(1)
			except Exception as e:
				print('Error engaging with tweet', tweet_id, e)
	except Exception as e:
		print('Search error', e)


def reply_to_keyword(api: Optional[tweepy.API], keyword: str, reply_text: str, limit: int = 10):
	"""Reply to recent tweets containing keyword with reply_text.

	Be careful: replying to many tweets can be treated as spam. Keep limit small and run periodically.
	"""
	print(f'Searching to reply for keyword: {keyword}')
	if api is None:
		print(f'[SIMULATION] Would search and reply to up to {limit} tweets containing "{keyword}".')
		for i in range(min(5, limit)):
			print(f'[SIMULATION] Would reply to @user{i}: "@user{i} {reply_text}"')
		return

	try:
		for tweet in tweepy.Cursor(api.search, q=f'{keyword} -filter:retweets', lang='en', tweet_mode='extended').items(limit):
			tweet_id = tweet.id
			screen_name = tweet.user.screen_name
			reply = f'@{screen_name} {reply_text}'
			print(f'Would reply to @{screen_name}: "{reply}" (tweet id {tweet_id})')
			try:
				if DRY_RUN:
					print(f'[DRY RUN] Would post reply to {tweet_id}')
				else:
					api.update_status(status=reply, in_reply_to_status_id=tweet_id, auto_populate_reply_metadata=True)
					print('Replied to', tweet_id)
				time.sleep(1)
			except Exception as e:
				print('Error replying to', tweet_id, e)
	except Exception as e:
		print('Search error for reply', e)

# ---------- Main runner ----------

def main():
	# If you want to actually run actions, set DRY_RUN = False at top of file or via environment
	global DRY_RUN
	env_dry = os.getenv('TW_DRY_RUN')
	if env_dry is not None:
		DRY_RUN = env_dry.lower() not in ('0', 'false', 'no')

	# Load API client
	api = create_api()

	# 1) Follow back up to 30 users
	follow_back(api, limit=30)

	# 2) Engage with keywords: favorite and retweet up to 15 tweets
	keywords = ['python', 'coding', '100DaysOfCode']
	engage_with_keywords(api, keywords, limit=15)

	# 3) Reply to tweets matching a keyword
	reply_to_keyword(api, keyword='hello bot', reply_text='Thanks for the mention!')


if __name__ == '__main__':
	main()
