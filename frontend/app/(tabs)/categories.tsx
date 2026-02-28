import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import api from '../../utils/api';

interface Category {
  name: string;
  count: number;
}

export default function CategoriesScreen() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    fetchCategories();
  }, []);

  const fetchCategories = async () => {
    try {
      const response = await api.get('/categories');
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    } finally {
      setLoading(false);
    }
  };

  const getCategoryIcon = (category: string): keyof typeof Ionicons.glyphMap => {
    const lowerCategory = category.toLowerCase();
    if (lowerCategory.includes('tech') || lowerCategory.includes('program')) return 'code-slash';
    if (lowerCategory.includes('business') || lowerCategory.includes('finance')) return 'briefcase';
    if (lowerCategory.includes('health')) return 'fitness';
    if (lowerCategory.includes('entertain')) return 'film';
    if (lowerCategory.includes('educat') || lowerCategory.includes('learn')) return 'school';
    if (lowerCategory.includes('science')) return 'flask';
    if (lowerCategory.includes('sport')) return 'football';
    if (lowerCategory.includes('news')) return 'newspaper';
    if (lowerCategory.includes('travel')) return 'airplane';
    if (lowerCategory.includes('food')) return 'restaurant';
    if (lowerCategory.includes('fashion')) return 'shirt';
    if (lowerCategory.includes('design')) return 'color-palette';
    if (lowerCategory.includes('music')) return 'musical-notes';
    return 'bookmark';
  };

  const getCategoryColor = (index: number) => {
    const colors = [
      { bg: '#dbeafe', text: '#1e40af' },
      { bg: '#fce7f3', text: '#9f1239' },
      { bg: '#d1fae5', text: '#065f46' },
      { bg: '#fef3c7', text: '#92400e' },
      { bg: '#ede9fe', text: '#5b21b6' },
      { bg: '#fee2e2', text: '#991b1b' },
    ];
    return colors[index % colors.length];
  };

  const renderCategoryItem = ({ item, index }: { item: Category; index: number }) => {
    const colors = getCategoryColor(index);
    return (
      <TouchableOpacity
        style={[styles.categoryCard, { backgroundColor: colors.bg }]}
        onPress={() => router.push(`/category/${encodeURIComponent(item.name)}`)}
      >
        <View style={styles.categoryIcon}>
          <Ionicons name={getCategoryIcon(item.name)} size={32} color={colors.text} />
        </View>
        <Text style={[styles.categoryName, { color: colors.text }]}>{item.name}</Text>
        <Text style={[styles.categoryCount, { color: colors.text }]}>
          {item.count} {item.count === 1 ? 'link' : 'links'}
        </Text>
      </TouchableOpacity>
    );
  };

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Categories</Text>
        <Text style={styles.headerSubtitle}>
          {categories.length} {categories.length === 1 ? 'category' : 'categories'}
        </Text>
      </View>

      {categories.length === 0 ? (
        <View style={styles.emptyContainer}>
          <Ionicons name="grid-outline" size={64} color="#d1d5db" />
          <Text style={styles.emptyTitle}>No categories yet</Text>
          <Text style={styles.emptyText}>
            Categories are automatically created when you add links
          </Text>
        </View>
      ) : (
        <FlatList
          data={categories}
          renderItem={renderCategoryItem}
          keyExtractor={(item) => item.name}
          numColumns={2}
          contentContainerStyle={styles.listContent}
          columnWrapperStyle={styles.columnWrapper}
        />
      )}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f9fafb',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f9fafb',
  },
  header: {
    paddingHorizontal: 20,
    paddingVertical: 16,
    backgroundColor: '#ffffff',
    borderBottomWidth: 1,
    borderBottomColor: '#e5e7eb',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1f2937',
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 4,
  },
  listContent: {
    padding: 12,
  },
  columnWrapper: {
    justifyContent: 'space-between',
  },
  categoryCard: {
    flex: 1,
    margin: 8,
    padding: 20,
    borderRadius: 16,
    minHeight: 140,
    justifyContent: 'center',
    alignItems: 'center',
  },
  categoryIcon: {
    marginBottom: 12,
  },
  categoryName: {
    fontSize: 16,
    fontWeight: '600',
    marginBottom: 4,
    textAlign: 'center',
  },
  categoryCount: {
    fontSize: 14,
    fontWeight: '500',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 32,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#1f2937',
    marginTop: 16,
  },
  emptyText: {
    fontSize: 14,
    color: '#6b7280',
    marginTop: 8,
    textAlign: 'center',
  },
});
