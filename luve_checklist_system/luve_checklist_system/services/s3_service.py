# Copyright (c) 2026, h3lltronik and contributors
# For license information, please see license.txt

"""
Servicio de AWS S3: conexión y generación de pre-signed URLs (PUT/GET).
"""

from __future__ import annotations

from typing import TypedDict

import boto3
from botocore.client import Config
from botocore.exceptions import ClientError


class S3ConnectionParams(TypedDict, total=False):
	access_key: str
	secret_key: str
	bucket: str
	region: str
	endpoint_url: str | None


class S3Service:
	"""
	Servicio instanciable para operaciones con AWS S3.
	Recibe en el constructor los parámetros de conexión.
	Expone métodos para generar pre-signed URLs (PUT y GET).
	"""

	def __init__(
		self,
		*,
		access_key: str,
		secret_key: str,
		bucket: str,
		region: str,
		endpoint_url: str | None = None,
	) -> None:
		self._access_key = access_key
		self._secret_key = secret_key
		self._bucket = bucket
		self._region = region
		self._endpoint_url = endpoint_url

	def _get_client(self):  # noqa: ANN201
		client_kw: dict = {
			"service_name": "s3",
			"region_name": self._region,
			"aws_access_key_id": self._access_key,
			"aws_secret_access_key": self._secret_key,
			"config": Config(signature_version="s3v4"),
		}
		if self._endpoint_url:
			client_kw["endpoint_url"] = self._endpoint_url
		return boto3.client(**client_kw)

	def generate_presigned_put(
		self,
		object_key: str,
		content_type: str,
		expires_in: int = 3600,
	) -> str:
		"""Genera una pre-signed URL para subir un objeto (PUT)."""
		client = self._get_client()
		try:
			url = client.generate_presigned_url(
				ClientMethod="put_object",
				Params={
					"Bucket": self._bucket,
					"Key": object_key,
					"ContentType": content_type,
				},
				ExpiresIn=expires_in,
			)
		except ClientError as e:
			raise RuntimeError(f"Error generando pre-signed PUT para {object_key}") from e
		return url

	def generate_presigned_get(
		self,
		object_key: str,
		expires_in: int = 3600,
	) -> str:
		"""Genera una pre-signed URL para descargar un objeto (GET)."""
		client = self._get_client()
		try:
			url = client.generate_presigned_url(
				ClientMethod="get_object",
				Params={
					"Bucket": self._bucket,
					"Key": object_key,
				},
				ExpiresIn=expires_in,
			)
		except ClientError as e:
			raise RuntimeError(f"Error generando pre-signed GET para {object_key}") from e
		return url
