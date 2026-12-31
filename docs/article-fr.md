# LocalStack vs AWS : jusqu'où peut-on tester son infrastructure localement ?

*Brouillon de travail — premiers tests manuels documentés ; intégration Terraform et comparaison AWS encore à réaliser.*

Déployer une infrastructure AWS pour chaque modification Terraform est-il toujours nécessaire ? LocalStack permet d'exécuter sur un poste ou un runner de CI des API compatibles avec de nombreux services AWS. L'objectif n'est pas de remplacer AWS en production, mais de réduire le nombre de déploiements nécessaires pour valider une modification.

Le [dépôt GitHub public du laboratoire](https://github.com/Max-cfn/kloud-localstack-lab) contient le Terraform, le code Lambda et les tests reproductibles.

## Un pipeline d'ingestion pour la comparaison

Un fichier synthétique déposé dans S3 déclenche une notification dans SQS ; une Lambda lit le message puis indexe le nom, l'ETag et la taille de l'objet dans DynamoDB. Le même module Terraform est utilisé en local et sur AWS, avec deux configurations de provider et deux états séparés. Une DLQ permet de préparer un test d'erreur.

En local, les services sont accessibles par l'endpoint de LocalStack et utilisent des identifiants fictifs. Sur AWS, les API réelles sont utilisées dans un compte sandbox, avec des identifiants temporaires et une liste de comptes autorisés.

## Ce que l'on peut réellement comparer

S3 est un excellent candidat : upload, téléchargement et intégrité des objets peuvent être testés de bout en bout. L'intégration événementielle est plus intéressante qu'une série de simples tests CRUD car elle sollicite plusieurs services ensemble. On mesurera également la durée des déploiements, la latence observée de l'indexation, les erreurs, les retries et les écarts de configuration.

Une API disponible ne garantit ni une parité comportementale complète, ni les mêmes limites, performances, règles IAM, capacités KMS ou mécanismes de haute disponibilité. Les tests AWS restent nécessaires avant mise en production.

### Premiers résultats sur le poste local

Sur LocalStack 2026.12.2 (Hobby), j'ai créé une file SQS depuis le Resource Browser, envoyé un message JSON fictif et retrouvé ce message dans la liste. J'ai également créé une table DynamoDB, inséré des métadonnées synthétiques et retrouvé l'enregistrement. Les deux ressources de démonstration ont ensuite été supprimées.

![Message de démonstration dans la file SQS locale](screenshots/localstack-sqs-message.jpg)

![Métadonnées fictives insérées manuellement dans DynamoDB](screenshots/localstack-dynamodb-item.jpg)

S3 a en revanche présenté une erreur de signature au moment de lister les buckets via l'interface, bien que le service soit indiqué comme actif. La validation des signatures est activée dans le lab ; il reste à vérifier si l'erreur se reproduit avec le SDK et les identifiants fictifs. Ce cas illustre la nécessité de tester le chemin d'accès réellement utilisé par son application.

Ces opérations manuelles isolées valident des fonctions de SQS et DynamoDB dans l'émulateur ; elles ne valident pas encore la chaîne événementielle ni la parité avec AWS. Le [journal des observations](evidence.md) détaille les résultats et le blocage S3.

## Local ne signifie pas automatiquement souverain

Pour une entreprise, le principal intérêt est de conserver les données de test et l'infrastructure de validation sous son contrôle, de limiter l'exposition de ses identifiants AWS et de pouvoir itérer sans créer en permanence des ressources distantes. Toutefois, l'exécution locale ne suffit pas à démontrer l'absence de transferts ni l'autonomie de fonctionnement : il faut vérifier l'activation de licence, les téléchargements d'images et de dépendances, la télémétrie, les sauvegardes et la localisation des runners.

LocalStack a changé son modèle de licence en mars 2026 : le plan Hobby est destiné au non-commercial, les usages en entreprise relèvent des offres payantes et l'image Enterprise est conçue pour les environnements hors ligne. Cette dépendance fournisseur fait partie de l'analyse, comme le coût récurrent pour une équipe.

Dans le même esprit que les IA locales, un agent de développement exécuté sur site pourrait tester du code orienté AWS contre un bac à sable local sans disposer d'identifiants cloud de production.

La bonne stratégie n'est pas « tout local » ou « tout cloud » : tests unitaires à chaque commit, intégration locale fréquente, puis intégration AWS ciblée et contrôles de sécurité réels avant la mise en production.

### Un intérêt pour les POC au-delà d'AWS

LocalStack propose aussi des émulateurs distincts pour Azure (preview publique gratuite au moment de la rédaction) et Snowflake (offre Base à partir de 29 USD par licence et par mois en facturation annuelle). Pour Azure, on peut envisager un POC autour de Blob Storage, de Service Bus ou de Functions ; côté Snowflake, tester des requêtes SQL et des pipelines dbt ou Airflow avant de consommer des crédits. Leur couverture varie et ce laboratoire ne les teste pas.

Pour AWS, le plan Hobby est gratuit pour un usage non commercial ; Base et Ultimate coûtent respectivement 39 et 89 USD par licence et par mois en facturation annuelle, et Enterprise est sur devis. Pour dix développeurs, cela représente 4 680 ou 10 680 USD par an hors taxes. La comparaison FinOps doit donc inclure la licence, le CPU/RAM des runners, les images et le coût de maintenance, mais aussi le temps gagné et les coûts AWS évités. Ces prix ne sont pas une mesure de rentabilité.
## Sources primaires

- [AWS Prescriptive Guidance — testing AWS infrastructure using LocalStack and Terraform](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/test-aws-infra-localstack-terraform.html)
- [LocalStack — S3](https://docs.localstack.cloud/aws/services/s3/)
- [LocalStack — Terraform](https://docs.localstack.cloud/aws/connecting/infrastructure-as-code/terraform/)
- [LocalStack — plans et licences](https://docs.localstack.cloud/aws/licensing/)
- [LocalStack — image Enterprise](https://docs.localstack.cloud/aws/customization/other-installations/enterprise-image/)
- [AWS — bonnes pratiques pour tester Terraform](https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/best-practices-for-testing.html)

- [LocalStack — pricing](https://www.localstack.cloud/pricing)
- [LocalStack for Azure — preview et licence](https://docs.localstack.cloud/azure/getting-started/auth-token/)
- [LocalStack for Snowflake — présentation](https://docs.localstack.cloud/snowflake/getting-started/)
