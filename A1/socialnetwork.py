# 获得一个朋友圈
def get_friendly_dict(friend_list):
    friendly_dict = {}  
    for friend1, friend2 in friend_list:
        if friend1 not in friendly_dict:
            friendly_dict[friend1] = set()
        if friend2 not in friendly_dict:
            friendly_dict[friend2] = set()
        friendly_dict[friend1].add(friend2)
        friendly_dict[friend2].add(friend1)  
    return friendly_dict

bestie_dict = get_friendly_dict([('kim', 'sandy'), ('kim', 'alex'), ('sandy', 'alex'), ('kim', 'glenn')])
print(bestie_dict)
print("\n")

# 获得一个人的一级朋友
def friend_besties(individual, bestie_dict):
    if individual in bestie_dict:
        return sorted(list(bestie_dict[individual]))
    else:
        return []

print(friend_besties('kim', {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}))
print(friend_besties('sandy', {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}))
print(friend_besties('ali', {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}))
print("\n")

#获得某个人的二级朋友
def friend_second_besties(individual, bestie_dict):
    """
    参数:
    - individual: 表示社交网络中某个个体的字符串ID
    - bestie_dict: 包含社交网络中每个个体的朋友集合的字典
    """
    if individual not in bestie_dict:
        return []
    direct_friends = bestie_dict[individual]
    second_degree_friends = set()
    for friend in direct_friends:
        if friend in bestie_dict:
            second_degree_friends.update(bestie_dict[friend])
    second_degree_friends.discard(individual)
    second_degree_friends -= direct_friends
    return sorted(list(second_degree_friends))

print(friend_second_besties('glenn', {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}))
print(friend_second_besties('kim', {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}))
print("\n")

def friend_besties(person, bestie_dict):
    if person in bestie_dict:
        return bestie_dict[person]
    return set()

def friend_second_besties(person, bestie_dict):
    second_besties = set()
    direct_friends = friend_besties(person, bestie_dict)
    for friend in direct_friends:
        friend_friends = friend_besties(friend, bestie_dict)
        second_besties.update(friend_friends)
    second_besties.discard(person)
    second_besties -= direct_friends
    return second_besties

def besties_coverage(individuals, bestie_dict, relationship_list):
    """参数:
    - individuals: 个体ID字符串的列表
    - bestie_dict: 包含每个个体的好友集合的字典
    - relationship_list: 关系函数列表"""
    # 获取社交网络中的所有人
    all_people = set(bestie_dict.keys())
    for friends in bestie_dict.values():
        all_people.update(friends)
    covered_people = set(individuals)
    # 对于每个指定的个体，应用每个关系函数来找到更多的人
    for person in individuals:
        for relationship_func in relationship_list:
            related_people = relationship_func(person, bestie_dict)
            covered_people.update(related_people)
    total_people = len(all_people)
    coverage = len(covered_people) / total_people if total_people > 0 else 0
    return coverage

print(besties_coverage(['glenn'], {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, []))
print(besties_coverage(['glenn'], {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, [friend_besties]))
print(besties_coverage(['glenn'], {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, [friend_second_besties]))
print(besties_coverage(['glenn'], {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, [friend_besties, friend_second_besties]))
print("\n")


def friendly_prediction(unknown_user, features, bestie_dict, feat_dict):
    """
    基于用户社交网络预测用户的属性。
    
    参数:
    - unknown_user: 要预测属性的用户ID字符串
    - features: 要预测的特征集合
    - bestie_dict: 包含每个用户的好友集合的字典
    - feat_dict: 包含每个用户已知属性的字典
    
    返回:
    - 包含预测特征及其预测值列表的字典
    """
    direct_friends = bestie_dict.get(unknown_user, set())
    second_friends = set()
    for friend in direct_friends:
        friend_friends = bestie_dict.get(friend, set())
        second_friends.update(friend_friends)
    second_friends.discard(unknown_user)
    second_friends -= direct_friends
    
    predictions = {}
    
    for feature in features:
        # 获取直接好友的该特征属性
        friend_attributes = [] # 创建一个列表存储属性值
        for friend in direct_friends:
            if friend in feat_dict and feature in feat_dict[friend]:
                friend_attributes.append(feat_dict[friend][feature])
        if friend_attributes:
            # 计算每个属性值的出现次数
            attr_counts = {}
            for attr in friend_attributes:
                attr_counts[attr] = attr_counts.get(attr, 0) + 1
            max_count = max(attr_counts.values()) if attr_counts else 0
            most_common = [attr for attr, count in attr_counts.items() if count == max_count]
            most_common.sort()           
            predictions[feature] = most_common
        else: # 如果直接好友没有该特征的属性，尝试二级好友
            second_attributes = []
            for friend in second_friends:
                if friend in feat_dict and feature in feat_dict[friend]:
                    second_attributes.append(feat_dict[friend][feature])
            if second_attributes:
                attr_counts = {}
                for attr in second_attributes:
                    attr_counts[attr] = attr_counts.get(attr, 0) + 1
                max_count = max(attr_counts.values()) if attr_counts else 0
                most_common = [attr for attr, count in attr_counts.items() if count == max_count]
                most_common.sort()        
                predictions[feature] = most_common
            else:
                predictions[feature] = []
    return predictions

print(friendly_prediction('glenn', {'favourite author', 'university'}, {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, {'glenn': {'university': ''}, 'kim': {'favourite author': 'AA Milne'}, 'sandy': {'favourite author': 'JRR Tolkien', "university": "清北大学"}, 'alex': {'favourite author': 'AA Milne', 'university': '南东大学'}}))
print(friendly_prediction('kim', {'university'}, {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, {'glenn': {'university': ''}, 'kim': {'favourite author': 'AA Milne'}, 'sandy': {'favourite author': 'JRR Tolkien', "university": "清北大学"}, 'alex': {'favourite author': 'AA Milne', 'university': '南东大学'}}))
print(friendly_prediction('kim', {'birthplace'}, {'kim': {'sandy', 'alex', 'glenn'}, 'sandy': {'kim', 'alex'}, 'alex': {'kim', 'sandy'}, 'glenn': {'kim'}}, {'glenn': {'university': ''}, 'kim': {'favourite author': 'AA Milne'}, 'sandy': {'favourite author': 'JRR Tolkien', "university": "清北大学"}, 'alex': {'favourite author': 'AA Milne', 'university': '南东大学'}}))